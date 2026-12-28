"""Long-term climate and soil / regolith layers for the South Australian drylands study.

    from src_climate import sample
    df = sample(lon, lat)          # numpy arrays, WGS84 degrees -> DataFrame, float32, NaN = no data

Everything is clipped once to the South Australia box (plus a small margin) and kept
as float32 GeoTIFFs in physical units under data/cache/arid/climate/. A second call
reads only those files.

Column prefixes: cl_w_ = the layer exists WORLDWIDE, cl_a_ = AUSTRALIA ONLY.

WORLDWIDE (cl_w_)
-----------------
CHELSA V2.1 climatologies 1981-2010, Karger et al., WSL / EnviDat
  doi 10.16904/envidat.228, licence CC0 1.0, 30 arc-seconds (about 1 km), point value (bilinear)
  https://os.zhdk.cloud.switch.ch/chelsav2/GLOBAL/climatologies/1981-2010/bio/CHELSA_<x>_1981-2010_V.2.1.tif
    cl_w_rain_mm         bio12            mean annual rainfall, mm
    cl_w_rain_wetq_mm    bio16            rainfall of the wettest quarter (3-month total), mm
    cl_w_rain_dryq_mm    bio17            rainfall of the driest quarter (3-month total), mm
    cl_w_rain_coldq_mm   bio19            rainfall of the coldest quarter (winter rain), mm
    cl_w_rain_season_cv  bio15            rainfall seasonality, coefficient of variation of monthly rain, %
    cl_w_temp_c          bio1             mean annual air temperature, deg C
    cl_w_pet_mm          pet_penman_mean  potential evapotranspiration (Penman), 12 x monthly mean, mm / year
    cl_w_aridity         derived          cl_w_rain_mm / cl_w_pet_mm (UNEP style, < 0.2 = arid, < 0.5 = semi-arid)
  Sea is masked with the PET layer's own no-data mask.

SoilGrids 2.0, ISRIC World Soil Information, licence CC BY 4.0, 250 m (Interrupted Goode Homolosine)
  https://files.isric.org/soilgrids/latest/data/<prop>/<prop>_100-200cm_mean.vrt
  depth interval 100-200 cm, point value and mean within 1 km (_1k)
    cl_w_sg_sand_pct     sand             sand, % of fine earth by mass
    cl_w_sg_clay_pct     clay             clay, % of fine earth by mass
    cl_w_sg_coarse_pct   cfvo             coarse fragments (> 2 mm), % by volume
    cl_w_sg_bulkdens     bdod             bulk density of fine earth, g / cm3

SoilGrids 2017 absolute depth to bedrock, Shangguan et al. 2017 (doi 10.1002/2016MS000686),
  Beijing Normal University / ISRIC, licence CC BY 4.0, 250 m
  https://files.isric.org/soilgrids/former/2017-03-10/data/BDTICM_M_250m_ll.tif
    cl_w_bedrock_depth_m (+ _1k)          modelled depth to bedrock, m
  WARNING: this model was FITTED TO DRILLERS' LOGS of water bores (depth at which rock was
  met), Australian bores included. It holds no yield, level or salinity, but it is not
  independent of bore records: see BORE_FITTED below and decide before using it.

AUSTRALIA ONLY (cl_a_)
----------------------
9-second climatology for continental Australia 1976-2005, summary variables with elevation and
  radiative adjustment, Harwood et al., CSIRO, doi 10.4225/08/5afa9f7d1a552, licence CC BY 4.0,
  9 arc-seconds (about 250 m), point value (bilinear)
  https://data.csiro.au/collection/csiro:32093  (files "Precipitation 1990.zip", "Aridity Index 1990.zip",
  listed by https://data.csiro.au/dap/ws/v2/collections/41979/data ; one member of each zip is streamed)
    cl_a_rain_mm         PTA              mean annual rainfall, mm (station based: the more exact rainfall here,
                                          about 4 % off 16 weather stations against about 10 % for CHELSA)
    cl_a_moisture_index  ADM              "aridity index, annual mean" of the source: it behaves as the mean of the
                                          twelve monthly rainfall / pan-evaporation ratios, so it is NOT the UNEP
                                          index and the 0.2 / 0.5 limits do not apply to it
    cl_a_aridity         derived          cl_a_rain_mm / cl_w_pet_mm: the UNEP style index with the exact Australian
                                          rainfall over the CHELSA Penman PET. Use this one to class drylands in
                                          Australia (CHELSA rain is about a third too high on the Adelaide plains)

Soil and Landscape Grid of Australia (SLGA), CSIRO / TERN, licence CC BY 4.0, 3 arc-seconds (about 90 m)
  read through the CSIRO Data Access Portal, which needs no login (the same files on
  data.tern.org.au need an API key). Files are found through
  https://data.csiro.au/dap/ws/v2/collections/<id>/data ; cached at about 180 m (first
  overview level), regolith depth at about 250 m. Point value and mean within 1 km (_1k).
    cl_a_soil_depth_m    DES_000_200_EV_N_P_AU_TRN_C_20190901.tif   depth of soil, m (0 to 2), doi 10.25919/djdn-5x77, id 63360
    cl_a_clay_pct        CLY_100_200_EV_N_P_AU_TRN_N_20210902.tif   clay %, 100-200 cm, doi 10.25919/hc4s-3130, id 63379
    cl_a_sand_pct        SND_100_200_EV_N_P_AU_TRN_N_20210902.tif   sand %, 100-200 cm, id 63366
    cl_a_awc_mm          AWC_Total_mm_to_2m.tif                     available water capacity summed to 2 m, mm, doi 10.25919/4jwj-na34, id 63384
    cl_a_regolith_depth_m DER_000_999_EV_N_P_AU_NAT_C_20150601.tif  depth of regolith, m, doi 10.4225/08/55C9472F05295, id 63378
  WARNING: depth of regolith was FITTED TO 128,033 WATER-BORE LITHOLOGY LOGS from the National
  Groundwater Information System (see BORE_FITTED).

Not included: WorldClim 2.1 (non-commercial licence, no redistribution), CGIAR aridity index
(not needed, CHELSA gives PET), Pelletier 2016 regolith thickness (ORNL DAAC needs a login),
TerraClimate (its current normals are built from CHELSA, so it adds nothing independent).
"""

import io
import sys
import time
import zipfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import rasterio
from rasterio.transform import Affine
from rasterio.windows import Window, from_bounds

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CACHE, ROOT  # noqa: E402

DIR = CACHE / "climate"
DIR.mkdir(parents=True, exist_ok=True)

MARGIN = 0.15
WEST, SOUTH, EAST, NORTH = 128.9 - MARGIN, -38.2 - MARGIN, 141.1 + MARGIN, -25.9 + MARGIN
UA = "research-client"
GDAL_ENV = dict(
    GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
    GDAL_HTTP_USERAGENT=UA,
    GDAL_HTTP_MAX_RETRY="6",
    GDAL_HTTP_RETRY_DELAY="5",
    GDAL_HTTP_TIMEOUT="180",
)

# Columns whose source model was fitted to water-bore drillers' logs (depth to rock only).
BORE_FITTED = [
    "cl_w_bedrock_depth_m", "cl_w_bedrock_depth_m_1k",
    "cl_a_regolith_depth_m", "cl_a_regolith_depth_m_1k",
]

CHELSA = "https://os.zhdk.cloud.switch.ch/chelsav2/GLOBAL/climatologies/1981-2010/bio/CHELSA_{}_1981-2010_V.2.1.tif"
CHELSA_LAYERS = {  # column -> CHELSA name (PET first: it carries the sea mask)
    "cl_w_pet_mm": "pet_penman_mean",
    "cl_w_rain_mm": "bio12",
    "cl_w_rain_wetq_mm": "bio16",
    "cl_w_rain_dryq_mm": "bio17",
    "cl_w_rain_coldq_mm": "bio19",
    "cl_w_rain_season_cv": "bio15",
    "cl_w_temp_c": "bio1",
}
SOILGRIDS = "https://files.isric.org/soilgrids/latest/data/{0}/{0}_100-200cm_mean.vrt"
SOILGRIDS_LAYERS = {  # column -> (property, factor to physical units)
    "cl_w_sg_sand_pct": ("sand", 0.1),
    "cl_w_sg_clay_pct": ("clay", 0.1),
    "cl_w_sg_coarse_pct": ("cfvo", 0.1),
    "cl_w_sg_bulkdens": ("bdod", 0.01),
}
BEDROCK = "https://files.isric.org/soilgrids/former/2017-03-10/data/BDTICM_M_250m_ll.tif"
DAP = "https://data.csiro.au/dap/ws/v2/collections/{}/data"
CLIM9S = {  # column -> (collection id, zip file, member)
    "cl_a_rain_mm": (41979, "Precipitation 1990.zip", "PTA.flt"),
    "cl_a_moisture_index": (41979, "Aridity Index 1990.zip", "ADM.flt"),
}
SLGA_COG = {  # column -> (collection id, file name ending)
    "cl_a_soil_depth_m": (63360, "DES_000_200_EV_N_P_AU_TRN_C_20190901.tif"),
    "cl_a_clay_pct": (63379, "CLY_100_200_EV_N_P_AU_TRN_N_20210902.tif"),
    "cl_a_sand_pct": (63366, "SND_100_200_EV_N_P_AU_TRN_N_20210902.tif"),
    "cl_a_awc_mm": (63384, "AWC_Total_mm_to_2m.tif"),
}
SLGA_DER = (63378, "DER_000_999_EV_N_P_AU_NAT_C_20150601.tif")

COARSE = list(CHELSA_LAYERS) + list(CLIM9S)  # bilinear point value only
FINE = list(SOILGRIDS_LAYERS) + ["cl_w_bedrock_depth_m"] + list(SLGA_COG) + ["cl_a_regolith_depth_m"]

COLUMNS = (
    ["cl_w_rain_mm", "cl_w_pet_mm", "cl_w_aridity", "cl_w_rain_wetq_mm", "cl_w_rain_dryq_mm",
     "cl_w_rain_coldq_mm", "cl_w_rain_season_cv", "cl_w_temp_c", "cl_a_rain_mm", "cl_a_aridity", "cl_a_moisture_index"]
    + [c + s for c in FINE for s in ("", "_1k")]
)

_lock = threading.Lock()


def _log(*a):
    print("[src_climate]", *a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- cache files

def _path(col):
    return DIR / f"{col}.tif"


def _save(col, arr, transform, crs):
    arr = np.asarray(arr, dtype="float32")
    tmp = DIR / f"{col}.tmp.tif"
    with rasterio.open(tmp, "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1,
                       dtype="float32", crs=crs, transform=transform, nodata=np.nan,
                       compress="deflate", predictor=3, tiled=True, blockxsize=512, blockysize=512) as ds:
        ds.write(arr, 1)
    tmp.replace(_path(col))


def _load(col):
    with rasterio.open(_path(col)) as ds:
        return ds.read(1), ds.transform, ds.crs


# ---------------------------------------------------------------- remote reads

def _remote_window(url, bounds, row_step=1, overview_level=None, threads=4, chunk=None, batch=128):
    """Read the window covering `bounds` (in the raster's CRS) from a remote GeoTIFF.

    row_step > 1 reads only every row_step-th row (the middle one of each group); that is
    the only way to thin a file stored as full-width strips. Returns array, transform, crs,
    no-data value, scale, offset.
    """
    env = dict(GDAL_ENV)
    if chunk:
        env["CPL_VSIL_CURL_CHUNK_SIZE"] = str(chunk)
    kw = {} if overview_level is None else {"overview_level": overview_level}
    with rasterio.Env(**env), rasterio.open("/vsicurl/" + url, **kw) as ds:
        w = from_bounds(*bounds, ds.transform).round_offsets().round_lengths()
        c0, r0, wd, ht = int(w.col_off), int(w.row_off), int(w.width), int(w.height)
        ht -= ht % row_step
        meta = (ds.crs, ds.nodata, ds.scales[0], ds.offsets[0], ds.dtypes[0])
        t0 = ds.transform * Affine.translation(c0, r0) * Affine.scale(1, row_step)
    nrow = ht // row_step
    out = np.empty((nrow, wd), dtype=meta[4])
    edges = np.linspace(0, nrow, threads + 1).astype(int)

    def work(k):
        a, b = edges[k], edges[k + 1]
        with rasterio.Env(**env), rasterio.open("/vsicurl/" + url, **kw) as ds:
            if row_step == 1:
                for i in range(a, b, batch):
                    j = min(b, i + batch)
                    out[i:j] = ds.read(1, window=Window(c0, r0 + i, wd, j - i))
            else:
                for i in range(a, b):
                    out[i] = ds.read(1, window=Window(c0, r0 + i * row_step + row_step // 2, wd, 1))[0]

    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(work, range(threads)))
    return out, t0, meta[0], meta[1], meta[2], meta[3]


def _to_float(raw, nodata, scale=1.0, offset=0.0):
    a = raw.astype("float32")
    bad = ~np.isfinite(a)
    if nodata is not None and np.isfinite(nodata):
        bad |= raw == nodata
    a = a * np.float32(scale) + np.float32(offset)
    a[bad] = np.nan
    return a


def _dap_link(collection, name):
    """Fresh time-limited public download link for one file of a CSIRO DAP collection."""
    r = requests.get(DAP.format(collection), headers={"User-Agent": UA, "Accept": "application/json"}, timeout=120)
    r.raise_for_status()
    for f in r.json()["file"]:
        if f["filename"].endswith(name):
            return f["presignedLink"]["href"]
    raise FileNotFoundError(f"{name} not in CSIRO collection {collection}")


class _HttpFile(io.RawIOBase):
    """Seekable read-only file over HTTP range requests, so a zip member can be streamed.

    Blocks are fetched `par` at a time in parallel, ahead of the read position."""

    def __init__(self, url, block=1 << 18, par=1):
        self.url = url
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        r = self.s.get(url, headers={"Range": "bytes=0-0"}, timeout=120)
        r.raise_for_status()
        self.size = int(r.headers["Content-Range"].split("/")[1])
        self.pos, self.fetched = 0, 0
        self.configure(block, par)

    def configure(self, block, par):
        self.block, self.par, self.cache = block, par, {}

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos

    def _fetch(self, k):
        a, b = k * self.block, min(self.size, (k + 1) * self.block)
        for attempt in range(6):
            try:
                r = requests.get(self.url, headers={"Range": f"bytes={a}-{b - 1}", "User-Agent": UA}, timeout=300)
                r.raise_for_status()
                if len(r.content) != b - a:
                    raise IOError("short read")
                return k, r.content
            except Exception:
                time.sleep(5 * (attempt + 1))
        raise IOError("range request failed")

    def _block(self, k):
        if k not in self.cache:
            last = (self.size - 1) // self.block
            want = [j for j in range(k, min(last, k + self.par - 1) + 1)]
            with ThreadPoolExecutor(len(want)) as ex:
                got = dict(ex.map(self._fetch, want))
            self.fetched += sum(len(v) for v in got.values())
            self.cache = got
        return self.cache[k]

    def read(self, n=-1):
        n = self.size - self.pos if n < 0 else min(n, self.size - self.pos)
        out = bytearray()
        while n > 0:
            k, o = divmod(self.pos, self.block)
            piece = self._block(k)[o:o + n]
            out += piece
            self.pos += len(piece)
            n -= len(piece)
        return bytes(out)

    def readinto(self, b):
        d = self.read(len(b))
        b[:len(d)] = d
        return len(d)


# ---------------------------------------------------------------- builders

def _build_chelsa():
    todo = [c for c in CHELSA_LAYERS if not _path(c).exists()]
    if not todo:
        return
    raws = {}
    for col, name in CHELSA_LAYERS.items():  # PET always, for the sea mask
        if col in todo or col == "cl_w_pet_mm":
            if col == "cl_w_pet_mm" and col not in todo:
                continue
            t = time.time()
            raws[col] = _remote_window(CHELSA.format(name), (WEST, SOUTH, EAST, NORTH), threads=3, chunk=1 << 20)
            _log(f"CHELSA {name}: {raws[col][0].shape} in {time.time() - t:.0f} s")
    if "cl_w_pet_mm" in raws:
        raw, T, crs, nd, sc, off = raws["cl_w_pet_mm"]
        pet = _to_float(raw, 65535, sc, off) * 12.0  # kg m-2 month-1 -> mm per year
        _save("cl_w_pet_mm", pet, T, crs)
    sea = ~np.isfinite(_load("cl_w_pet_mm")[0])
    for col, (raw, T, crs, nd, sc, off) in raws.items():
        if col == "cl_w_pet_mm":
            continue
        a = _to_float(raw, 65535, sc, off)
        a[sea] = np.nan
        _save(col, a, T, crs)


def _build_clim9s(col):
    if _path(col).exists():
        return
    coll, zname, member = CLIM9S[col]
    t = time.time()
    hf = _HttpFile(_dap_link(coll, zname))
    z = zipfile.ZipFile(io.BufferedReader(hf, 1 << 16))
    hdr = dict(l.split()[:2] for l in z.read(member[:-4] + ".hdr").decode().splitlines() if l.strip())
    ncols, nrows, cell = int(hdr["ncols"]), int(hdr["nrows"]), float(hdr["cellsize"])
    xll, yll, nodata = float(hdr["xllcorner"]), float(hdr["yllcorner"]), float(hdr["NODATA_value"])
    top = yll + nrows * cell
    r0, r1 = int((top - NORTH) / cell), int(np.ceil((top - SOUTH) / cell))
    c0, c1 = int((WEST - xll) / cell), int(np.ceil((EAST - xll) / cell))
    out = np.empty((r1 - r0, c1 - c0), "float32")
    rowbytes = ncols * 4
    hf.configure(1 << 22, 4)  # the long stream: 4 MB blocks, four at a time
    with z.open(member) as f:  # deflate stream: rows above the box must be read and dropped
        skip = r0 * rowbytes
        while skip > 0:
            skip -= len(f.read(min(skip, 1 << 24)))
        for i in range(0, r1 - r0, 256):
            j = min(r1 - r0, i + 256)
            buf = f.read((j - i) * rowbytes)
            out[i:j] = np.frombuffer(buf, "<f4").reshape(j - i, ncols)[:, c0:c1]
    out[out == nodata] = np.nan
    _save(col, out, Affine(cell, 0, xll + c0 * cell, 0, -cell, top - r0 * cell), "EPSG:4326")
    _log(f"CSIRO 9s {member}: {out.shape}, {hf.fetched / 1e6:.0f} MB in {time.time() - t:.0f} s")


def _build_soilgrids(col):
    if _path(col).exists():
        return
    prop, factor = SOILGRIDS_LAYERS[col]
    from rasterio.warp import transform_bounds
    t = time.time()
    url = SOILGRIDS.format(prop)
    with rasterio.Env(**GDAL_ENV), rasterio.open("/vsicurl/" + url) as ds:
        b = transform_bounds("EPSG:4326", ds.crs, WEST, SOUTH, EAST, NORTH, densify_pts=41)
        w = from_bounds(*b, ds.transform).round_offsets().round_lengths()
        raw = ds.read(1, window=w)
        T, crs, nd = ds.window_transform(w), ds.crs, ds.nodata
    _save(col, _to_float(raw, nd, factor), T, crs)
    _log(f"SoilGrids {prop}: {raw.shape} in {time.time() - t:.0f} s")


def _build_bedrock():
    col = "cl_w_bedrock_depth_m"
    if _path(col).exists():
        return
    t = time.time()
    raw, T, crs, nd, sc, off = _remote_window(BEDROCK, (WEST, SOUTH, EAST, NORTH), threads=4, chunk=1 << 21, batch=64)
    _save(col, _to_float(raw, nd, 0.01), T, crs)  # cm -> m
    _log(f"depth to bedrock: {raw.shape} in {time.time() - t:.0f} s")


def _build_slga(col):
    if _path(col).exists():
        return
    coll, name = SLGA_COG[col]
    t = time.time()
    raw, T, crs, nd, sc, off = _remote_window(_dap_link(coll, name), (WEST, SOUTH, EAST, NORTH),
                                              overview_level=0, threads=4, batch=256)
    _save(col, _to_float(raw, nd), T, crs)
    _log(f"SLGA {name}: {raw.shape} in {time.time() - t:.0f} s")


def _build_regolith():
    col = "cl_a_regolith_depth_m"
    if _path(col).exists():
        return
    t = time.time()
    # full-width strips, no overviews: every third row, then mean of three columns (about 250 m)
    raw, T, crs, nd, sc, off = _remote_window(_dap_link(*SLGA_DER), (WEST, SOUTH, EAST, NORTH), row_step=3, threads=6)
    a = _to_float(raw, nd)
    a = a[:, : a.shape[1] - a.shape[1] % 3]
    a = a.reshape(a.shape[0], -1, 3)
    n = np.isfinite(a).sum(2)
    a = np.where(n > 0, np.nansum(a, 2) / np.maximum(n, 1), np.nan)
    _save(col, a, T * Affine.scale(3, 1), crs)
    _log(f"SLGA depth of regolith: {a.shape} in {time.time() - t:.0f} s")


def build(only=None):
    """Download and clip whatever is missing. Climate first: it is the most needed."""
    jobs = [("chelsa", _build_chelsa, ())]
    jobs += [(c, _build_clim9s, (c,)) for c in CLIM9S]
    jobs += [(c, _build_soilgrids, (c,)) for c in SOILGRIDS_LAYERS]
    jobs += [(c, _build_slga, (c,)) for c in SLGA_COG]
    jobs += [("bedrock", _build_bedrock, ()), ("regolith", _build_regolith, ())]
    with _lock:
        for name, fn, args in jobs:
            if only and not any(o in name for o in only):
                continue
            try:
                fn(*args)
            except Exception as e:  # a failed layer stays NaN and is tried again next call
                _log(f"WARNING {name} not built: {type(e).__name__}: {e}")


# ---------------------------------------------------------------- sampling

def _frac_index(T, x, y):
    """Fractional row and column of pixel centres."""
    return (y - T.f) / T.e - 0.5, (x - T.c) / T.a - 0.5


def _bilinear(arr, T, x, y):
    """Bilinear value; where some of the four neighbours are no-data the rest are reweighted."""
    r, c = _frac_index(T, x, y)
    r0, c0 = np.floor(r).astype(int), np.floor(c).astype(int)
    fr, fc = r - r0, c - c0
    num = np.zeros(len(x))
    den = np.zeros(len(x))
    H, W = arr.shape
    for dr, dc, wgt in ((0, 0, (1 - fr) * (1 - fc)), (0, 1, (1 - fr) * fc), (1, 0, fr * (1 - fc)), (1, 1, fr * fc)):
        rr, cc = r0 + dr, c0 + dc
        ok = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
        v = np.full(len(x), np.nan)
        v[ok] = arr[rr[ok], cc[ok]]
        ok &= np.isfinite(v)
        num[ok] += v[ok] * wgt[ok]
        den[ok] += wgt[ok]
    return np.where(den > 1e-6, num / np.maximum(den, 1e-6), np.nan).astype("float32")


def _point_and_disc(arr, T, x, y, my, mx, radius=1000.0):
    """Value of the pixel holding the point, and mean of pixel centres within `radius` metres.

    my, mx: pixel height and width in metres (mx may vary per point)."""
    r, c = _frac_index(T, x, y)
    r0, c0 = np.round(r).astype(int), np.round(c).astype(int)
    H, W = arr.shape
    inside = (r0 >= 0) & (r0 < H) & (c0 >= 0) & (c0 < W)
    pt = np.full(len(x), np.nan, "float32")
    pt[inside] = arr[r0[inside], c0[inside]]
    mx = np.broadcast_to(np.asarray(mx, float), x.shape)
    ny, nx = int(np.ceil(radius / my)), int(np.ceil(radius / mx.min()))
    s = np.zeros(len(x))
    n = np.zeros(len(x))
    for dy in range(-ny, ny + 1):
        rr = r0 + dy
        for dx in range(-nx, nx + 1):
            cc = c0 + dx
            ok = ((rr - r) * my) ** 2 + ((cc - c) * mx) ** 2 <= radius ** 2
            ok &= (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
            v = arr[rr[ok], cc[ok]]
            f = np.isfinite(v)
            idx = np.flatnonzero(ok)[f]
            s[idx] += v[f]
            n[idx] += 1
    return pt, np.where(n > 0, s / np.maximum(n, 1), np.nan).astype("float32")


def sample(lon, lat):
    """lon, lat: numpy arrays in WGS84 degrees. Returns a pandas DataFrame, one row per point, same order."""
    lon = np.asarray(lon, dtype="float64").ravel()
    lat = np.asarray(lat, dtype="float64").ravel()
    build()
    out = {c: np.full(len(lon), np.nan, "float32") for c in COLUMNS}
    for col in COARSE:
        if _path(col).exists():
            arr, T, _ = _load(col)
            out[col] = _bilinear(arr, T, lon, lat)
    pet = np.where(out["cl_w_pet_mm"] > 0, out["cl_w_pet_mm"], np.nan)
    out["cl_w_aridity"] = (out["cl_w_rain_mm"] / pet).astype("float32")
    out["cl_a_aridity"] = (out["cl_a_rain_mm"] / pet).astype("float32")
    for col in FINE:
        if not _path(col).exists():
            continue
        arr, T, crs = _load(col)
        if crs.is_geographic:
            x, y = lon, lat
            my, mx = 111320.0 * abs(T.e), 111320.0 * abs(T.a) * np.cos(np.radians(lat))
        else:
            from pyproj import Transformer
            x, y = Transformer.from_crs("EPSG:4326", crs.to_wkt(), always_xy=True).transform(lon, lat)
            x, y = np.asarray(x), np.asarray(y)
            my, mx = abs(T.e), abs(T.a)
        out[col], out[col + "_1k"] = _point_and_disc(arr, T, x, y, my, mx)
        del arr
    return pd.DataFrame({c: out[c].astype("float32") for c in COLUMNS})


TOWNS = {  # name: lon, lat, long-term mean annual rainfall at the weather station, mm (approximate)
    "Adelaide (Kent Town)": (138.622, -34.921, 548), "Adelaide Airport": (138.52, -34.95, 440),
    "Mount Gambier": (140.77, -37.75, 710), "Oodnadatta": (135.45, -27.56, 176),
    "Coober Pedy": (134.72, -29.03, 160), "Port Augusta": (137.72, -32.51, 245),
    "Ceduna": (133.70, -32.13, 295), "Port Lincoln": (135.86, -34.72, 485),
    "Woomera": (136.80, -31.16, 185), "Marree": (138.06, -29.65, 163),
    "Renmark": (140.68, -34.20, 255), "Clare": (138.59, -33.82, 630),
    "Murray Bridge": (139.23, -35.12, 345), "Leigh Creek": (138.42, -30.60, 220),
    "Moomba": (140.20, -28.11, 175), "Naracoorte": (140.73, -36.98, 525),
}


if __name__ == "__main__":
    pts = pd.read_csv(CACHE / "probe_points.csv")
    t = time.time()
    df = sample(pts.lon.values, pts.lat.values)
    print(f"{len(df)} probe points, {len(df.columns)} columns, {time.time() - t:.1f} s")
    print(f"{'column':30s} {'finite':>7s} {'min':>9s} {'median':>9s} {'max':>9s}")
    for c in df.columns:
        v = df[c].values
        f = np.isfinite(v)
        if f.any():
            print(f"{c:30s} {f.mean():7.3f} {np.nanmin(v):9.3f} {np.nanmedian(v):9.3f} {np.nanmax(v):9.3f}")
        else:
            print(f"{c:30s} {0.0:7.3f} {'-':>9s} {'-':>9s} {'-':>9s}")
    if "--towns" in sys.argv:
        tw = sample(np.array([v[0] for v in TOWNS.values()]), np.array([v[1] for v in TOWNS.values()]))
        tw.insert(0, "station_mm", [v[2] for v in TOWNS.values()])
        tw.index = list(TOWNS)
        with pd.option_context("display.width", 250, "display.max_columns", 60, "display.float_format", "{:.2f}".format):
            print(tw[["station_mm", "cl_a_rain_mm", "cl_w_rain_mm", "cl_a_aridity", "cl_w_aridity", "cl_a_moisture_index", "cl_w_pet_mm", "cl_w_temp_c",
                      "cl_w_rain_wetq_mm", "cl_w_rain_dryq_mm"]])
            print(tw[[c for c in tw.columns if not c.endswith("_1k") and c in FINE]])
