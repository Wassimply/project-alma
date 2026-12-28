"""Vegetation and surface behaviour across the year and across years (prefix vg_).

NOTE: these columns describe greenness. They are kept apart from the other source
modules on purpose and are meant to be tested separately.

All layers: Digital Earth Australia, Geoscience Australia, CC BY 4.0, no login.
Public bucket s3://dea-public-data, read over HTTPS at
https://dea-public-data.s3.ap-southeast-2.amazonaws.com/derivative/<product>/<version>/x<XX>/y<YY>/<period>/
Tiles are 96 km cloud-optimised GeoTIFFs in Australian Albers (EPSG:3577), native 30 m.
Each tile is read at its third overview (factor 8, 240 m, block average of the 30 m data)
and mosaicked once over South Australia into data/cache/arid/veg/<layer>.tif.

1. Fractional Cover Percentiles, annual: ga_ls_fc_pc_cyear_3, version 4-0-0
   .../ga_ls_fc_pc_cyear_3/4-0-0/x48/y35/2020--P1Y/ga_ls_fc_pc_cyear_3_x48y35_2020--P1Y_final_pv_pc_10.tif
   Bands pv (green vegetation), npv (dry vegetation), bs (bare soil); 10th, 50th and 90th
   percentile of the calendar year, in percent cover (0 to 100). Years 1990, 2000, 2010, 2020.
   Where a tile has no file for a year the nearest available year is used; the year actually
   used per tile is in data/cache/arid/veg/manifest.json.
2. Water Observations, multi-year statistics: ga_ls_wo_fq_myear_3, version 2-1-0, 1987 to 2025
   .../ga_ls_wo_fq_myear_3/2-1-0/x48/y35/1987--P39Y/ga_ls_wo_fq_myear_3_x48y35_1987--P39Y_final_frequency.tif
   Share of clear observations that were water (0 to 1).
3. Landsat 8/9 annual geomedian, 2020: ga_ls8cls9c_gm_cyear_3, version 4-0-0
   .../ga_ls8cls9c_gm_cyear_3/4-0-0/x48/y35/2020--P1Y/ga_ls8cls9c_gm_cyear_3_x48y35_2020--P1Y_final_nbart_red.tif
   Surface reflectance times 10,000 for blue, green, red, nir, swir_1, swir_2.

Columns: vg_<band><pc>_<year> and vg_<band><pc>_<year>_1k for the fractional cover,
vg_wofs and vg_wofs_1k, vg_gm_<band>_2020 (point only). The point value is the 240 m cell
holding the point; _1k is the mean of the 240 m cells whose centre lies within 1.1 km.
"""

import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import requests
from pyproj import Transformer
from rasterio.transform import from_origin

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

DIR = common.CACHE / "veg"
DIR.mkdir(parents=True, exist_ok=True)
BUCKET = "https://dea-public-data.s3.ap-southeast-2.amazonaws.com"
AGENT = "research-client"
WORKERS = 8

# DEA summary grid: 96 km tiles, origin of tile x0,y0 in EPSG:3577.
TILE_M, GRID_X0, GRID_Y0 = 96000.0, -4416000.0, -6912000.0
OVERVIEW, TILE_PX, RES = 2, 400, 240.0  # third overview = factor 8
TX0, TX1, TY0, TY1 = 42, 55, 28, 43  # tiles covering lon 128.85..141.45, lat -38.25..-25.65
NX, NY = (TX1 - TX0 + 1) * TILE_PX, (TY1 - TY0 + 1) * TILE_PX
LEFT, TOP = GRID_X0 + TX0 * TILE_M, GRID_Y0 + (TY1 + 1) * TILE_M
TRANSFORM = from_origin(LEFT, TOP, RES, RES)

FC, FC_VER = "ga_ls_fc_pc_cyear_3", "4-0-0"
WO, WO_VER = "ga_ls_wo_fq_myear_3", "2-1-0"
GM, GM_VER = "ga_ls8cls9c_gm_cyear_3", "4-0-0"
YEARS = (1990, 2000, 2010, 2020)
FC_BANDS = [(b, p) for b in ("pv", "npv", "bs") for p in (10, 50, 90)]
GM_BANDS = ("blue", "green", "red", "nir", "swir_1", "swir_2")
GM_YEAR = 2020

GDAL_ENV = dict(
    GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
    CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
    GDAL_HTTP_USERAGENT=AGENT,
    GDAL_HTTP_MAX_RETRY="4",
    GDAL_HTTP_RETRY_DELAY="3",
    GDAL_HTTP_TIMEOUT="60",
    VSI_CACHE="FALSE",
)

TILES = [(x, y) for x in range(TX0, TX1 + 1) for y in range(TY0, TY1 + 1)]


def _get(url, params=None):
    for attempt in range(5):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": AGENT}, timeout=60)
            if r.status_code == 200:
                return r.text
        except requests.RequestException:
            pass
        time.sleep(2 + 3 * attempt)
    raise RuntimeError(f"no answer from {url} {params}")


def _periods(product, version, tile):
    """Period folders (for example '2020--P1Y') that exist for one tile."""
    x, y = tile
    prefix = f"derivative/{product}/{version}/x{x:02d}/y{y:02d}/"
    text = _get(BUCKET + "/", {"list-type": "2", "delimiter": "/", "prefix": prefix})
    if "<IsTruncated>true" in text:
        raise RuntimeError(f"listing cut off for {prefix}")
    return sorted(m for m in re.findall(r"<Prefix>" + re.escape(prefix) + r"([^<]+)/</Prefix>", text))


def _manifest():
    """Which periods exist per tile and product. Listed once, kept in manifest.json."""
    path = DIR / "manifest.json"
    if path.exists():
        return json.loads(path.read_text())
    out = {}
    for product, version in ((FC, FC_VER), (WO, WO_VER), (GM, GM_VER)):
        with ThreadPoolExecutor(WORKERS) as pool:
            found = list(pool.map(lambda t: _periods(product, version, t), TILES))
        out[product] = {f"{x},{y}": p for (x, y), p in zip(TILES, found) if p}
    # the year used per tile for each wanted epoch (nearest available)
    used = {}
    for year in YEARS:
        used[str(year)] = {}
        for key, periods in out[FC].items():
            have = sorted(int(p[:4]) for p in periods if p.endswith("--P1Y"))
            used[str(year)][key] = min(have, key=lambda v: (abs(v - year), v))
    out["fc_year_used"] = used
    path.write_text(json.dumps(out))
    return out


def _url(product, version, tile, period, band):
    x, y = tile
    return (f"{BUCKET}/derivative/{product}/{version}/x{x:02d}/y{y:02d}/{period}/"
            f"{product}_x{x:02d}y{y:02d}_{period}_final_{band}.tif")


def _read(url):
    """One tile at 240 m as float32 with NaN, or None if it cannot be read."""
    for attempt in range(4):
        try:
            with rasterio.Env(**GDAL_ENV):
                with rasterio.open("/vsicurl/" + url, overview_level=OVERVIEW) as src:
                    a = src.read(1)
                    nodata = src.nodata
            if a.shape != (TILE_PX, TILE_PX):
                raise RuntimeError(f"unexpected shape {a.shape} for {url}")
            a = a.astype(np.float32)
            if nodata is not None and not np.isnan(nodata):
                a[a == nodata] = np.nan
            return a
        except rasterio.errors.RasterioIOError:
            time.sleep(3 + 4 * attempt)
    return None


def _mosaic(name, jobs):
    """jobs: {tile: url}. Builds data/cache/arid/veg/<name>.tif once and returns its path."""
    path = DIR / f"{name}.tif"
    if path.exists():
        return path
    grid = np.full((NY, NX), np.nan, np.float32)
    tiles = list(jobs)
    failed = []
    with ThreadPoolExecutor(WORKERS) as pool:
        for (x, y), a in zip(tiles, pool.map(lambda t: _read(jobs[t]), tiles)):
            if a is None:
                failed.append(jobs[(x, y)])
                continue
            r, c = (TY1 - y) * TILE_PX, (x - TX0) * TILE_PX
            grid[r:r + TILE_PX, c:c + TILE_PX] = a
    if failed:
        with open(DIR / "failed.log", "a") as f:
            f.write("\n".join(failed) + "\n")
        if len(failed) > 0.02 * len(tiles):
            raise RuntimeError(f"{name}: {len(failed)} of {len(tiles)} tiles failed, see failed.log")
    tmp = path.with_suffix(".part")
    with rasterio.open(tmp, "w", driver="GTiff", height=NY, width=NX, count=1, dtype="float32",
                       crs="EPSG:3577", transform=TRANSFORM, nodata=np.nan, compress="deflate",
                       tiled=True, blockxsize=512, blockysize=512) as dst:
        dst.write(grid, 1)
    tmp.rename(path)
    return path


def _layers():
    """(column stem, wants _1k, builder) for every layer; building is lazy and cached."""
    man = _manifest()
    out = []
    for year in YEARS:
        used = man["fc_year_used"][str(year)]
        for band, pc in FC_BANDS:
            jobs = {}
            for key, y_used in used.items():
                tile = tuple(int(v) for v in key.split(","))
                jobs[tile] = _url(FC, FC_VER, tile, f"{y_used}--P1Y", f"{band}_pc_{pc}")
            out.append((f"vg_{band}{pc}_{year}", True, f"fc_{band}{pc}_{year}", jobs))
    jobs = {}
    for key, periods in man[WO].items():
        tile = tuple(int(v) for v in key.split(","))
        jobs[tile] = _url(WO, WO_VER, tile, sorted(periods)[-1], "frequency")
    out.append(("vg_wofs", True, "wofs_frequency", jobs))
    for band in GM_BANDS:
        jobs = {}
        for key, periods in man[GM].items():
            tile = tuple(int(v) for v in key.split(","))
            if f"{GM_YEAR}--P1Y" in periods:
                jobs[tile] = _url(GM, GM_VER, tile, f"{GM_YEAR}--P1Y", f"nbart_{band}")
        out.append((f"vg_gm_{band}_{GM_YEAR}", False, f"gm_{band}_{GM_YEAR}", jobs))
    return out


def build():
    """Download everything once."""
    for stem, _, name, jobs in _layers():
        t = time.time()
        fresh = not (DIR / f"{name}.tif").exists()
        _mosaic(name, jobs)
        if fresh:
            print(f"{name}: {len(jobs)} tiles in {time.time() - t:.0f} s", flush=True)


_TO_ALBERS = Transformer.from_crs(4326, 3577, always_xy=True)
_R = int(np.ceil(1100.0 / RES))
_OFF = [(dr, dc) for dr in range(-_R, _R + 1) for dc in range(-_R, _R + 1)
        if (dr * RES) ** 2 + (dc * RES) ** 2 <= 1100.0 ** 2]


def sample(lon, lat):
    """lon, lat: numpy arrays in WGS84 degrees. Returns a pandas DataFrame, one row per point, same order."""
    lon = np.asarray(lon, float)
    lat = np.asarray(lat, float)
    X, Y = _TO_ALBERS.transform(lon, lat)
    with np.errstate(invalid="ignore"):
        col = np.floor((X - LEFT) / RES)
        row = np.floor((TOP - Y) / RES)
    inside = np.isfinite(col) & np.isfinite(row) & (col >= 0) & (col < NX) & (row >= 0) & (row < NY)
    col = np.where(inside, col, 0).astype(np.int64)
    row = np.where(inside, row, 0).astype(np.int64)
    out = {}
    for stem, want_1k, name, jobs in _layers():
        with rasterio.open(_mosaic(name, jobs)) as src:
            grid = src.read(1)
        v = grid[row, col]
        v[~inside] = np.nan
        out[stem] = v.astype(np.float32)
        if want_1k:
            total = np.zeros(len(lon), np.float64)
            count = np.zeros(len(lon), np.int32)
            for dr, dc in _OFF:
                r, c = row + dr, col + dc
                ok = inside & (r >= 0) & (r < NY) & (c >= 0) & (c < NX)
                w = grid[np.where(ok, r, 0), np.where(ok, c, 0)]
                ok &= np.isfinite(w)
                total += np.where(ok, w, 0.0)
                count += ok
            with np.errstate(invalid="ignore", divide="ignore"):
                out[stem + "_1k"] = np.where(count > 0, total / count, np.nan).astype(np.float32)
    return pd.DataFrame(out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        build()
        sys.exit()
    pts = pd.read_csv(common.CACHE / "probe_points.csv")
    t0 = time.time()
    df = sample(pts.lon.values, pts.lat.values)
    print(f"{len(df)} points, {df.shape[1]} columns, {time.time() - t0:.0f} s")
    for c in df.columns:
        v = df[c].values
        f = np.isfinite(v)
        if f.any():
            print(f"{c:22s} finite {f.mean():.3f}  min {np.nanmin(v):9.3f}  median {np.nanmedian(v):9.3f}  max {np.nanmax(v):9.3f}")
        else:
            print(f"{c:22s} finite 0.000")
