"""Download elevation, mapped geology, faults, aquifers and unused recordings; turn the maps into grids."""

import concurrent.futures as cf
import hashlib
import json
import os
import subprocess
import time
import urllib.parse
from collections import Counter

import numpy as np
import rasterio
import shapefile
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject
from scipy.ndimage import distance_transform_edt

from common import BOTTOM, CACHE, LEFT, RIGHT, TOP
from stations import ITEMS, files

os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="6")
SHEETS = ["Niagara", "FingerLakes", "HudsonMohawk", "Adirondack", "LowerHudson"]
MUSEUM = "https://nysm.nysed.gov/sites/default/files/"
AQUIFERS = (
    "https://services6.arcgis.com/DZHaqZm9cxOD4CWM/arcgis/rest/services/"
    "Unconsolidated_Aquifers_250K___Upstate_NY/FeatureServer"
)


def curl(url, path, *extra):
    if not path.exists():
        part = path.with_suffix(".part")
        cmd = ["curl", "-fsSL", "--retry", "3", "-m", "600", *extra, "-o", str(part)]
        subprocess.run([*cmd, url], check=True)
        part.replace(path)
    return path


def elevation():
    """Copernicus GLO-30 satellite radar elevation, resampled to a 30 m grid."""
    path = CACHE / "dem30.npy"
    if path.exists():
        return
    shape = ((TOP - BOTTOM) // 30, (RIGHT - LEFT) // 30)
    grid, out = from_origin(LEFT, TOP, 30, 30), np.full(shape, np.nan, "float32")

    def tile(a):
        n = f"Copernicus_DSM_COG_10_N{a[0]:02d}_00_W{a[1]:03d}_00_DEM"
        url = f"/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif"
        try:
            with rasterio.open(url) as s:
                return a, s.read(1), s.transform, s.crs
        except rasterio.errors.RasterioIOError:
            return a, None, None, None

    with cf.ThreadPoolExecutor(10) as p:
        cells = [(la, lo) for la in range(40, 46) for lo in range(72, 81)]
        for a, z, transform, crs in p.map(tile, cells):
            if z is None:
                print("no tile", a)  # only open ocean at 40 N, 72 W
                continue
            t = np.full(shape, np.nan, "float32")
            reproject(
                z,
                t,
                src_transform=transform,
                src_crs=crs,
                dst_transform=grid,
                dst_crs="EPSG:32618",
                resampling=Resampling.bilinear,
                dst_nodata=np.nan,
            )
            out[np.isfinite(t)] = t[np.isfinite(t)]
    np.save(path, out)


def aquifers(layer):
    path = CACHE / f"aquifers{layer}.json"
    if not path.exists():
        rows, start = [], 0
        while True:
            q = dict(where="1=1", outFields="*", outSR=32618, f="geojson")
            q |= dict(resultOffset=start, resultRecordCount=1000)
            url = f"{AQUIFERS}/{layer}/query?" + urllib.parse.urlencode(q)
            d = json.loads(
                subprocess.run(["curl", "-s", "-m", "100", url], capture_output=True).stdout
            )
            rows += d["features"]
            start += len(d["features"])
            more = d.get("properties", {}).get("exceededTransferLimit")
            if not d["features"] or not (more or d.get("exceededTransferLimit")):
                break
        path.write_text(json.dumps(rows))
    return [
        (r["geometry"], r["properties"])
        for r in json.loads(path.read_text())
        if r["geometry"]
    ]


def maps():
    """Surface geology, bedrock, faults and mapped aquifers on a 60 m grid."""
    res = 60
    shape = ((TOP - BOTTOM) // res, (RIGHT - LEFT) // res)
    grid = from_origin(LEFT, TOP, res, res)

    def draw(items, name):
        common = Counter(k for _, k in items).most_common(250)
        labels = [""] + [k for k, _ in common]
        code = {k: i for i, k in enumerate(labels)}
        a = rasterize(
            [(g, code[k]) for g, k in items if code.get(k)],
            out_shape=shape,
            transform=grid,
            dtype="uint8",
        )
        np.savez_compressed(CACHE / f"{name}.npz", a=a, lab=labels)
        return a, labels

    def distance(mask, name):
        d = distance_transform_edt(~mask) * res
        np.save(CACHE / f"d_{name}.npy", d.astype("float32"))

    def shapes(path):
        with shapefile.Reader(str(path)) as s:
            return [
                (r.shape.__geo_interface__, r.record.as_dict())
                for r in s.iterShapeRecords()
                if r.shape.points
            ]

    agent = ("-A", "Mozilla/5.0")  # the museum site turns plain clients away
    surface, bed = [], []
    for s in SHEETS:
        p = curl(MUSEUM + s + "_Surficial_0.zip", CACHE / f"{s}.zip", *agent)
        surface += [(g, str(r["MATERIAL"]).strip().lower()) for g, r in shapes(p)]
        p = curl(MUSEUM + s + "_Bedrock.shp_.zip", CACHE / f"{s}_bed.zip", *agent)
        bed += [(g, str(r["MATERIAL"]).strip()) for g, r in shapes(p)]
    draw(surface, "surf")
    draw(bed, "bed")
    p = curl(MUSEUM + "2025-10/NYS_Faults.zip", CACHE / "faults.zip", *agent)
    lines = [(g, 1) for g, _ in shapes(p)]
    kw = dict(out_shape=shape, transform=grid, dtype="uint8")
    distance(rasterize(lines, all_touched=True, **kw) > 0, "fault")
    main = [(g, f"{r['YIELD']}|{r['TYPE']}") for g, r in aquifers(2)]
    a, labels = draw(main, "aq")
    high = [i for i, k in enumerate(labels) if k.startswith(">100")]
    middle = [i for i, k in enumerate(labels) if k.startswith(("10-100", "5-500"))]
    distance(np.isin(a, high), "high")
    distance(np.isin(a, high + middle), "mid")
    distance(a > 0, "any")
    distance(rasterize([(g, 1) for g, _ in aquifers(1)], **kw) > 0, "confined")


def recordings():
    """The published recordings of the ten unused surveys, checked against their MD5."""
    jobs = []
    for item, survey in ITEMS.items():
        jobs += [(survey, f) for f in files(item) if f["name"].lower().endswith(".zip")]
    jobs.sort(key=lambda j: j[1]["size"])

    def one(job):
        survey, f = job
        p = CACHE / "recordings" / survey / f["name"].replace(" ", "_")
        p.parent.mkdir(parents=True, exist_ok=True)
        for k in range(30):
            if p.exists():
                with p.open("rb") as b:
                    if hashlib.file_digest(b, "md5").hexdigest() == f["checksum"]["value"]:
                        return
            slow = ["--speed-limit", "2000", "--speed-time", "150", "-m", "1500"]
            subprocess.run(["curl", "-sfL", *slow, "-o", str(p), f["url"]])
            time.sleep(min(1 + k, 8))
        print("not downloaded", survey, f["name"])

    with cf.ThreadPoolExecutor(8) as p:
        list(p.map(one, jobs))


if __name__ == "__main__":
    elevation()
    maps()
    recordings()
