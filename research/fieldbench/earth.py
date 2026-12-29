"""Pre-sample EO in Maysan. Only opens public COGs listed in scenes.json."""

import concurrent.futures as cf
import gzip
import io
import json
import zipfile

import numpy as np
import pandas as pd
import rasterio
from fetch import CACHE, HERE, digest
from pyproj import Transformer


def maysan():
    with zipfile.ZipFile(CACHE / "maysan.zip") as z:
        return pd.read_csv(io.BytesIO(z.read(next(k for k in z.namelist() if k.endswith(".csv")))))


def read_scene(item):
    name, bands = item
    path = CACHE / (name + ".npz")
    if not path.exists():
        arrays = {}
        with rasterio.Env(
            GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
            GDAL_HTTP_MAX_RETRY="2",
            GDAL_HTTP_RETRY_DELAY="2",
            GDAL_HTTP_TIMEOUT="55",
        ):
            for key, url in bands.items():
                if not url.startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/"):
                    raise ValueError(url)
                with rasterio.open("/vsicurl/" + url) as src:
                    assert src.crs.to_epsg() == 32638 and src.width in (5490, 10980)
                    # Common 80 m neighbourhood grid from the public image overviews.
                    n = 1373
                    a = src.read(1, out_shape=(n, n))
                    bounds = np.array(tuple(src.bounds))
                    if arrays:
                        np.testing.assert_allclose(bounds, arrays["bounds"])
                    arrays[key], arrays["bounds"] = a, bounds
        np.savez_compressed(path, **arrays)
    print(name, digest(path)[:10], flush=True)


def sample(bands, xy):
    with np.load(bands) as a:
        left, _bottom, right, top = a["bounds"]
        scl = a["scl"]
        size = (right - left) / len(scl)
        red, green, nir, swir = [a[k].astype(float) / 10000 for k in ["red", "green", "nir", "swir16"]]
    valid = np.isin(scl, [4, 5, 6]) & (np.minimum.reduce([red, green, nir, swir]) > 0)
    fields = [
        red,
        green,
        nir,
        swir,
        (nir - red) / (nir + red + 1e-8),
        (nir - swir) / (nir + swir + 1e-8),
        (green - swir) / (green + swir + 1e-8),
    ]
    result = []
    for x, y in xy:
        r, c = int((top - y) / size), int((x - left) / size)
        if not (3 <= r < len(scl) - 3 and 3 <= c < len(scl) - 3):
            result.append([0] + [np.nan] * len(fields))
            continue
        at = np.s_[r - 3 : r + 4, c - 3 : c + 4]
        v = valid[at]
        result.append(
            [int(v.sum())] + [np.median(f[at][v]) if v.sum() >= 25 else np.nan for f in fields]
        )
    return np.array(result)


def seasons():
    df = maysan()
    xy = df[["Easting_UTM38N_m", "Northing_UTM38N_m"]].values
    scenes = json.loads((HERE / "scenes.json").read_text())
    data = []
    for month in ["02", "07"]:
        a = np.stack([sample(CACHE / (name + ".npz"), xy) for name in scenes if "2018" + month in name])
        data.append(a[np.argmax(a[:, :, 0], axis=0), np.arange(len(xy)), 1:])
    cols = ["red", "green", "nir", "swir", "ndvi", "ndmi", "mndwi"]
    out = pd.DataFrame(
        np.c_[data[0], data[1], data[1] - data[0]],
        columns=[f"{s}_{c}" for s in ["feb", "jul", "diff"] for c in cols],
    )
    out.insert(0, "Well_ID", df.Well_ID)
    out.to_csv(CACHE / "satellite.csv", index=False, float_format="%.8f")
    print("clear observations", np.isfinite(out[["feb_red", "jul_red"]]).sum().tolist(), flush=True)


def terrain(xy, epsg):
    """Elevation and multiscale relief in the Mapzen Skadi mosaic, in metres."""
    lon, lat = Transformer.from_crs(epsg, 4326, always_xy=True).transform(*np.array(xy).T)
    west, south = int(np.floor(lon.min())), int(np.floor(lat.min()))
    east, north = int(np.floor(lon.max())), int(np.floor(lat.max()))
    grid = np.full(
        ((north - south + 1) * 3600 + 1, (east - west + 1) * 3600 + 1), -32768, dtype=np.int16
    )
    for x in range(west, east + 1):
        for y in range(south, north + 1):
            path = CACHE / f"N{y:02}{'W' if x < 0 else 'E'}{abs(x):03}.hgt.gz"
            with gzip.open(path, "rb") as f:
                a = np.frombuffer(f.read(), dtype=">i2").reshape((3601, 3601))
            row, col = (north - y) * 3600, (x - west) * 3600
            grid[row : row + 3601, col : col + 3601] = a
    values = []
    for x, y in zip(lon, lat):
        r, c = round((north + 1 - y) * 3600), round((x - west) * 3600)
        z = float(grid[r, c])
        assert z > -32000
        feats = [z]
        for rad in [4, 15, 50, 150]:
            h = grid[max(r - rad, 0) : r + rad + 1, max(c - rad, 0) : c + rad + 1]
            v = h[h > -32000].astype(float)
            feats.extend([v.mean(), v.std(), z - v.mean(), z - v.min(), v.max() - z])
        values.append(feats)
    return np.array(values)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(read_scene, json.loads((HERE / "scenes.json").read_text()).items()))
    seasons()
