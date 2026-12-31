"""Acquire and align public raster data. No outcome columns are read."""

import concurrent.futures as cf
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / "data/cache/study09/malawi"
OUT = ROOT / "results/groundwater/study09"
CSV = "https://raw.githubusercontent.com/openwashdata/drillingdata/main/inst/extdata/drillingdata.csv"
RAIN = "https://data.chc.ucsb.edu/products/CHIRPS/v2.0/africa_monthly/tifs/"


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")


def get(item):
    name, url = item
    target = CACHE / name
    if not target.exists():
        part = target.with_suffix(target.suffix + ".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--max-time",
                "120",
                "--retry",
                "2",
                url,
                "-o",
                str(part),
            ],
            check=True,
        )
        part.replace(target)
    return name, sha(target)


def sites():
    f = pd.read_csv(
        CACHE / "drillingdata.csv", usecols=["date_of_drilling", "latitude", "longtude"]
    )
    f["date"] = pd.to_datetime(f.date_of_drilling, format="%d/%m/%Y", errors="coerce")
    f["x"], f["y"] = Transformer.from_crs(4326, 32736, always_xy=True).transform(
        f.longtude, f.latitude
    )
    f = f[(f.date.dt.year >= 2020) & (f.latitude < -13.8)].copy()
    xy = f[["x", "y"]].values
    tree = cKDTree(xy)
    _, f["cluster"] = connected_components(
        csr_matrix(tree.sparse_distance_matrix(tree, 100)), directed=False
    )
    f = f.sort_values(["date", "cluster"], kind="stable").drop_duplicates("cluster")
    f["area"] = np.where(
        f.longtude < 34.4, "central", np.where(f.latitude < -15.4, "south", "east")
    )
    f["year"] = f.date.dt.year
    return f


def tile_name(row):
    return f"S{int(-np.floor(row.latitude)):02}E{int(np.floor(row.longtude)):03}"


def resources(df):
    m = {"drillingdata.csv": CSV}
    for k in sorted(set(df.apply(tile_name, axis=1))):
        m[k + ".hgt.gz"] = (
            f"https://s3.amazonaws.com/elevation-tiles-prod/skadi/{k[:3]}/{k}.hgt.gz"
        )
    for y in range(2014, 2024):
        for i in range(1, 13):
            name = f"chirps-v2.0.{y}.{i:02}.tif.gz"
            m[name] = RAIN + name
    return m


def find_scenes(df):
    # Rank by cloud and missing area, never use outcomes or newer imagery.
    scenes = {}
    for season in ["wet", "dry"]:
        candidates = {}
        for item in json.loads((CACHE / f"{season}.json").read_text())["features"]:
            p = item["properties"]
            if p["proj:epsg"] != 32736:
                continue
            t = item["assets"]["red"]["proj:transform"]
            mask = df.x.between(t[2] + 400, t[2] + 109400) & df.y.between(
                t[-1] - 109400, t[-1] - 400
            )
            if not mask.any():
                continue
            key = p["grid:code"]
            penalty = p["eo:cloud_cover"] + p["s2:nodata_pixel_percentage"]
            candidates.setdefault(key, []).append((penalty, item["id"], item))
        for k, items in candidates.items():
            _, name, item = min(items, key=lambda a: a[:2])
            scenes[name] = dict(
                season=season,
                bands={
                    a: item["assets"][a]["href"]
                    for a in ["scl", "red", "nir", "swir16"]
                },
            )
    return scenes


def read_scene(item):
    name, meta = item
    arrays = {}
    for band, url in meta["bands"].items():
        assert url.startswith(
            "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/36/"
        )
        fp = CACHE / (name + "_" + band + ".npy")
        if not fp.exists():
            with rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_MAX_RETRY="2",
                GDAL_HTTP_RETRY_DELAY="2",
                GDAL_HTTP_TIMEOUT="55",
            ):
                with rasterio.open("/vsicurl/" + url) as src:
                    assert src.crs.to_epsg() == 32736 and src.width in (5490, 10980)
                    arr = src.read(1, out_shape=(1373, 1373))
                    np.save(CACHE / (name + "_bounds.npy"), np.array(tuple(src.bounds)))
                    np.save(fp, arr)
        arrays[band] = sha(fp)
    print("sampled", name, flush=True)
    arrays["bounds"] = sha(CACHE / (name + "_bounds.npy"))
    return name, arrays


def fetch():
    CACHE.mkdir(exist_ok=True, parents=True)
    get(("drillingdata.csv", CSV))
    df = sites()
    scenes = json.loads((HERE / "scenes09.json").read_text())
    with cf.ThreadPoolExecutor(5) as ex:
        tasks = [ex.submit(read_scene, item) for item in scenes.items()]
        inputs = resources(df)
        files = dict(ex.map(get, inputs.items()))
        media = dict(t.result() for t in tasks)
    sources = {
        "files": {k: dict(url=url, sha256=files[k]) for k, url in inputs.items()},
        "scenes": media,
    }
    target = HERE / "malawi_sources.json"
    if target.exists() and json.loads(target.read_text()) != sources:
        raise ValueError("malawi source changed")
    dump(target, sources)


if __name__ == "__main__" and "--fetch" in sys.argv:
    fetch()

GEO = ["elevation", "relief450", "sd450", "relief1500", "sd1500"]
SAT = ["wetNDVI", "wetNDMI", "dryNDVI", "dryNDMI"]
RAIN_COLS = ["dec", "oct_dec", "previous_year", "rain_anomaly"]


def raster_features():
    sources = json.loads((HERE / "malawi_sources.json").read_text())
    for name, e in sources["files"].items():
        assert sha(CACHE / name) == e["sha256"]
    for name, keys in sources["scenes"].items():
        for key, h in keys.items():
            assert sha(CACHE / f"{name}_{key}.npy") == h
    df = sites()
    # A centered target pixel in a 7 x 7 window at ~80 m. Retain more than half clear.
    for season in ["wet", "dry"]:
        clear = np.full(len(df), -1)
        out = np.full((len(df), 2), np.nan)
        for name, meta in json.loads((HERE / "scenes09.json").read_text()).items():
            if season != meta["season"]:
                continue
            left, bot, right, top = np.load(CACHE / f"{name}_bounds.npy")
            bands = [
                np.load(CACHE / f"{name}_{k}.npy", mmap_mode="r")
                for k in ["scl", "nir", "red", "swir16"]
            ]
            for i, row in enumerate(df.itertuples()):
                c, r = (
                    int((row.x - left) * 1373 / (right - left)),
                    int((top - row.y) * 1373 / (top - bot)),
                )
                if min(r, c) < 3 or max(r, c) >= 1370:
                    continue
                scl, nir, red, swir = [
                    b[r - 3 : r + 4, c - 3 : c + 4].astype(float) for b in bands
                ]
                mask = np.isin(scl, [4, 5, 6]) & (
                    np.minimum.reduce([nir, red, swir]) > 0
                )
                if mask.sum() > clear[i]:
                    clear[i] = mask.sum()
                    if clear[i] >= 25:
                        out[i] = [
                            np.median((nir[mask] - v[mask]) / (nir[mask] + v[mask]))
                            for v in [red, swir]
                        ]
        df[[season + "NDVI", season + "NDMI"]] = out
        df[season + "Valid"] = clear
    elev = {}
    for key, sub in df.groupby(df.apply(tile_name, axis=1)):
        tile = np.frombuffer(
            gzip.decompress((CACHE / (key + ".hgt.gz")).read_bytes()), dtype=">i2"
        ).reshape(3601, 3601)
        for row in sub.itertuples():
            c, r = round(row.longtude % 1 * 3600), round((1 - row.latitude % 1) * 3600)
            z = float(tile[r, c])
            assert z > -32000
            vals = [z]
            for rad in (15, 50):
                window = tile[
                    max(0, r - rad) : r + rad + 1, max(0, c - rad) : c + rad + 1
                ]
                v = window[window > -32000].astype(float)
                vals.extend([z - v.mean(), v.std()])
            elev[row.Index] = vals
    df[GEO] = pd.DataFrame.from_dict(elev, orient="index", columns=GEO)
    # For each annual batch, only complete calendar periods before January 1 are used.
    monthly = {}
    for y in range(2014, 2024):
        series = []
        for i in range(1, 13):
            with (
                rasterio.io.MemoryFile(
                    gzip.decompress(
                        (CACHE / f"chirps-v2.0.{y}.{i:02}.tif.gz").read_bytes()
                    )
                ) as a,
                a.open() as ds,
            ):
                vals = ds.read(1)
                rows, cols = rasterio.transform.rowcol(
                    ds.transform, df.longtude, df.latitude
                )
                series.append(vals[rows, cols])
        monthly[y] = np.asarray(series, dtype=float).T
        assert np.all(monthly[y] >= 0)
    rain = []
    for i, year in enumerate(df.year):
        a = monthly[year - 1][i]
        norm = np.mean([monthly[t][i].sum() for t in range(year - 6, year - 1)])
        rain.append([a[-1], a[-3:].sum(), a.sum(), a.sum() - norm])
    df[RAIN_COLS] = rain
    df.to_csv(CACHE / "features.csv", float_format="%.8f")
    return df


def verify_source():
    assert (
        sha(CACHE / "drillingdata.csv")
        == "c27042b52983391cfd9dc807e6f0d74dbb048898c6be5162031f7e63e711494b"
    )


def load():
    verify_source()
    assert (
        sha(CACHE / "features.csv")
        == "2b22d5507e1f8038b13754064474c879e7658386590184ebadc4dbb064983d84"
    )
    d = pd.read_csv(CACHE / "features.csv", index_col=0, parse_dates=["date"])
    test = d[(d.area == "south") & (d.year >= 2022)]
    dev = d[(d.area != "south") & (d.year < 2022)]
    prior = d[(d.area == "south") & (d.year < 2022)]
    dist = cKDTree(test[["x", "y"]].values).query(prior[["x", "y"]].values)[0]
    support = (
        prior[dist > 1000]
        .sort_values(["date", "cluster"], ascending=[False, True])
        .head(5)
    )
    assert len(support) == 5 and len(test) == 30
    return d, dev, support, test


def labels(index):
    verify_source()
    return (
        pd.read_csv(
            CACHE / "drillingdata.csv", usecols=["borehole_suitable_further_use"]
        )
        .iloc[:, 0]
        .map({"Yes": 1.0, "No": 0.0})
        .loc[index]
        .values
    )


if __name__ == "__main__" and "--prepare" in sys.argv:
    df = raster_features()
    for sub in load():
        print(len(sub), "clear wet and dry", sub[SAT].notna().all(axis=1).sum())
    print("support labels present", np.isfinite(labels(load()[2].index)).sum())
