"""Geoscience Australia national geophysical grids, clipped to South Australia (prefix gp_).

All layers: publisher Geoscience Australia (Commonwealth of Australia), licence CC BY 4.0, no login.
NCI = https://thredds.nci.org.au/thredds/dodsC/iv65/Geoscience_Australia_Geophysics_Reference_Data_Collection/
      national_geophysical_compilations/   (OPeNDAP index subsets of the South Australia box only)

Layer                                   File (under NCI unless a full URL)                               Native    Kept as
--------------------------------------  ---------------------------------------------------------------  --------  -------------
Radmap v4 2019 filtered potassium, % K  Radmap2019/Radmap2019-grid-k_conc-Filtered-AWAGS_RAD_2019.nc    0.001 deg  every 2nd cell
Radmap v4 2019 filtered thorium, ppm    Radmap2019/Radmap2019-grid-th_conc-Filtered-AWAGS_RAD_2019.nc   (~100 m)   (~200 m)
Radmap v4 2019 filtered uranium, ppm    Radmap2019/Radmap2019-grid-u_conc-Filtered-AWAGS_RAD_2019.nc
  eCat 131962 (K), 131967 (Th), 131974 (U); http://pid.geoscience.gov.au/dataset/ga/131962
Magnetic Anomaly Map of Australia 7th   Magmap2019/Magmap2019-grid-tmi_rtp-AWAGS_MAG_2019.nc            0.0008333  every 3rd cell
  edition 2019: TMI variable reduction  Magmap2019/Magmap2019-grid-tmi_rtp_1vd-AWAGS_MAG_2019.nc        deg        (~250 m)
  to pole (nT, eCat 131519) and its                                                                     (~80 m)
  first vertical derivative (nT/m,
  eCat 144752)
National Gravity Compilation 2019,      Gravmap2019/Gravmap2019-grid-grv_cscba-IncludesAirborne.nc      0.0041667  all cells
  includes airborne: complete spherical Gravmap2019/Gravmap2019-grid-grv_dtgir-IncludesAirborne.nc      deg        (~435 m)
  cap Bouguer anomaly (eCat 144783) and
  de-trended global isostatic residual
  (eCat 144775); published in um/s^2,
  converted here to mGal (1 mGal = 10 um/s^2)
Weathering Intensity Model of Australia https://d28rz98at9flks.cloudfront.net/123106/                   0.0008333  every 3rd cell
  (J. Wilford, 2019, eCat 123106,         national_Wii_RF_prediction.tif                                deg        (~250 m)
  doi 10.26186/5c6387a429914), index 1-6  (HTTP range requests of the needed rows only)                 (~90 m)

Terrestrial dose rate is not downloaded: it is computed from the three filtered grids with the standard
IAEA conversion GA uses for its own dose grid (13.078 K + 5.675 eU + 2.494 eTh, nGy/h).

Notes: radiometric values are clipped to physical ranges (K 0-15 %, eTh and eU 0-300 ppm) before averaging,
because the filtered grids keep small negative noise. Gravity (and partly magnetics) also has values offshore.
Point values are the grid cell under the point; `_1k`, `_5k` are means within 1 km and 5 km, `_sd5k` the
standard deviation within 5 km, `_grad` the horizontal gradient magnitude per km.

Left out: depth-of-regolith and cover-thickness / depth-to-basement grids (built from drill holes that include
water bores).

Cache: data/cache/arid/geophysics/  (raw_*.tif = clipped source grids, d_*.tif = neighbourhood rasters).
"""

import struct
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.transform import Affine
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

DIR = common.CACHE / "geophysics"
DIR.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-client"}
NCI = ("https://thredds.nci.org.au/thredds/dodsC/iv65/Geoscience_Australia_Geophysics_Reference_Data_Collection/"
       "national_geophysical_compilations/")
WII_URL = "https://d28rz98at9flks.cloudfront.net/123106/national_Wii_RF_prediction.tif"
MARGIN = 0.07  # degrees around the South Australia box, so 5 km neighbourhoods are complete at the edge
S, W, N, E = common.SOUTH - MARGIN, common.WEST - MARGIN, common.NORTH + MARGIN, common.EAST + MARGIN

# name: (file, stride, fill value, scale, valid range after scaling)
NCI_LAYERS = {
    "k": ("Radmap2019/Radmap2019-grid-k_conc-Filtered-AWAGS_RAD_2019.nc", 2, -99999.0, 1.0, (0.0, 15.0)),
    "th": ("Radmap2019/Radmap2019-grid-th_conc-Filtered-AWAGS_RAD_2019.nc", 2, -99999.0, 1.0, (0.0, 300.0)),
    "u": ("Radmap2019/Radmap2019-grid-u_conc-Filtered-AWAGS_RAD_2019.nc", 2, -99999.0, 1.0, (0.0, 300.0)),
    "tmi": ("Magmap2019/Magmap2019-grid-tmi_rtp-AWAGS_MAG_2019.nc", 3, -99999.0, 1.0, None),
    "mag1vd": ("Magmap2019/Magmap2019-grid-tmi_rtp_1vd-AWAGS_MAG_2019.nc", 3, -99999.0, 1.0, None),
    "boug": ("Gravmap2019/Gravmap2019-grid-grv_cscba-IncludesAirborne.nc", 1, -999999.0, 0.1, None),
    "iso": ("Gravmap2019/Gravmap2019-grid-grv_dtgir-IncludesAirborne.nc", 1, -999999.0, 0.1, None),
}
WII_STRIDE = 3
KM_PER_DEG = 110.95  # one degree of latitude at about 32 S


def _log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


_local = threading.local()


def _get(url, headers=None, tries=6, timeout=(30, 600)):
    last = None
    for k in range(tries):
        try:
            if not hasattr(_local, "s"):
                _local.s = requests.Session()  # one kept-alive connection per worker thread
            r = _local.s.get(url, headers={**UA, **(headers or {})}, timeout=timeout)
            if r.status_code in (200, 206):
                return r.content
            last = f"HTTP {r.status_code}"
        except requests.RequestException as e:  # network trouble: pause and retry
            last = repr(e)
            _local.__dict__.pop("s", None)
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"failed after {tries} tries: {url} ({last})")


def _dods_array(url, dtype, count):
    """One array from an OPeNDAP .dods answer (text header, 'Data:', two lengths, big-endian values)."""
    b = _get(url)
    i = b.index(b"\nData:\n") + 7
    n = struct.unpack(">I", b[i:i + 4])[0]
    a = np.frombuffer(b[i + 8:i + 8 + n * np.dtype(dtype).itemsize], dtype)
    if n != count or a.size != count:
        raise RuntimeError(f"short answer: wanted {count}, header {n}, got {a.size}: {url}")
    return a


def _write_tif(path, arr, transform):
    tmp = path.with_suffix(".tmp.tif")
    with rasterio.open(tmp, "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1,
                       dtype="float32", crs="EPSG:4283", transform=transform, nodata=np.nan,
                       tiled=True, blockxsize=512, blockysize=512, compress="deflate", predictor=3) as ds:
        ds.write(arr.astype("float32"), 1)
    tmp.replace(path)


def _read_tif(path):
    with rasterio.open(path) as ds:
        return ds.read(1), ds.transform


# ---------------------------------------------------------------- downloads

def _fetch_nci(name, pool):
    out = DIR / f"raw_{name}.tif"
    if out.exists():
        return
    file, stride, fill, scale, _ = NCI_LAYERS[name]
    base = NCI + file
    cf = DIR / f"coords_{name}.npz"
    if not cf.exists():
        das = _get(base + ".dds").decode()
        nlat = int(das.split("lat = ")[1].split("]")[0])
        nlon = int(das.split("lon = ")[1].split("]")[0])
        np.savez(cf, lat=_dods_array(base + ".dods?lat", ">f8", nlat), lon=_dods_array(base + ".dods?lon", ">f8", nlon))
    c = np.load(cf)
    lat, lon = c["lat"], c["lon"]
    assert lat[0] > lat[-1] and lon[0] < lon[-1], "expected north-up, west-to-east"
    ii = np.where((lat <= N) & (lat >= S))[0][::stride]
    jj = np.where((lon >= W) & (lon <= E))[0][::stride]
    parts = DIR / f"parts_{name}"
    parts.mkdir(exist_ok=True)
    rows_per = max(40, int(5e6 / (4 * len(jj))))
    jobs = [(a, ii[a:a + rows_per]) for a in range(0, len(ii), rows_per)]

    def one(job):
        a, rows = job
        p = parts / f"{a:06d}.npy"
        if p.exists():
            return
        url = f"{base}.dods?Band1.Band1[{rows[0]}:{stride}:{rows[-1]}][{jj[0]}:{stride}:{jj[-1]}]"
        arr = _dods_array(url, ">f4", len(rows) * len(jj)).reshape(len(rows), len(jj)).astype("float32")
        np.save(p.with_suffix(".tmp.npy"), arr)
        p.with_suffix(".tmp.npy").replace(p)

    _log(f"{name}: {len(ii)} x {len(jj)} cells in {len(jobs)} requests")
    list(pool.map(one, jobs))
    arr = np.concatenate([np.load(parts / f"{a:06d}.npy") for a, _ in jobs])
    arr[arr <= fill + 1] = np.nan
    arr *= scale
    dy, dx = (lat[ii[0]] - lat[ii[-1]]) / (len(ii) - 1), (lon[jj[-1]] - lon[jj[0]]) / (len(jj) - 1)
    _write_tif(out, arr, Affine(dx, 0, lon[jj[0]] - dx / 2, 0, -dy, lat[ii[0]] + dy / 2))
    for p in parts.glob("*.npy"):
        p.unlink()
    parts.rmdir()
    _log(f"{name}: saved, {np.isfinite(arr).mean():.1%} finite")


def _fetch_wii(pool):
    """The file is an 8 GB uncompressed float32 GeoTIFF with one row per strip, stored south-up.
    Only every third row inside the box is read, by HTTP range request, then every third column kept."""
    out = DIR / "raw_wii.tif"
    if out.exists():
        return
    with rasterio.Env(GDAL_HTTP_USERAGENT="research-client", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
        with rasterio.open("/vsicurl/" + WII_URL) as ds:
            t, h, w = ds.transform, ds.height, ds.width
            assert t.e > 0 and ds.dtypes[0] == "float32" and ds.compression is None and ds.block_shapes[0] == (1, w)
            lat = t.f + (np.arange(h) + 0.5) * t.e  # row 0 is the southern edge
            lon = t.c + (np.arange(w) + 0.5) * t.a
            rows = np.where((lat <= N) & (lat >= S))[0][::-1][::WII_STRIDE]  # north to south
            cols = np.where((lon >= W) & (lon <= E))[0]
            of = DIR / "wii_offsets.npy"
            if not of.exists():
                np.save(of, np.array([int(ds.get_tag_item(f"BLOCK_OFFSET_0_{r}", "TIFF", bidx=1)) for r in rows]))
            nodata = ds.nodata
    offs = np.load(of)
    parts = DIR / "parts_wii"
    parts.mkdir(exist_ok=True)
    per = 40
    jobs = list(range(0, len(rows), per))

    def one(a):
        p = parts / f"{a:06d}.npy"
        if p.exists():
            return
        block = np.empty((len(rows[a:a + per]), len(cols[::WII_STRIDE])), "float32")
        for k, o in enumerate(offs[a:a + per]):
            lo = int(o) + 4 * int(cols[0])
            b = _get(WII_URL, {"Range": f"bytes={lo}-{lo + 4 * len(cols) - 1}"}, timeout=(30, 120))
            if len(b) != 4 * len(cols):
                raise RuntimeError(f"wii row: wanted {4 * len(cols)} bytes, got {len(b)}")
            block[k] = np.frombuffer(b, "<f4")[::WII_STRIDE]
        np.save(p.with_suffix(".tmp.npy"), block)
        p.with_suffix(".tmp.npy").replace(p)

    _log(f"wii: {len(rows)} rows in {len(jobs)} groups")
    list(pool.map(one, jobs))
    arr = np.concatenate([np.load(parts / f"{a:06d}.npy") for a in jobs])
    arr[(arr == nodata) | (arr < -1e19) | ~np.isfinite(arr)] = np.nan
    d = t.a * WII_STRIDE
    _write_tif(out, arr, Affine(d, 0, lon[cols[0]] - d / 2, 0, -d, lat[rows[0]] + d / 2))
    for p in parts.glob("*.npy"):
        p.unlink()
    parts.rmdir()
    _log(f"wii: saved, {np.isfinite(arr).mean():.1%} finite")


def download(only=None, workers=6):
    with ThreadPoolExecutor(workers) as pool:
        for name in NCI_LAYERS:
            if only in (None, "nci", name):
                _fetch_nci(name, pool)
        if only in (None, "wii"):
            _fetch_wii(pool)


# ---------------------------------------------------------------- neighbourhood rasters

def _focal(arr, t, radius_km, want_sd=False, min_share=0.1):
    """Mean (and standard deviation) inside a circle of radius_km, ignoring gaps.
    The grid is in degrees, so the circle is an ellipse in cells, rebuilt for each band of latitude."""
    dy_km = -t.e * KM_PER_DEG
    ry = int(np.ceil(radius_km / dy_km))
    mean = np.full(arr.shape, np.nan, "float32")
    sd = np.full(arr.shape, np.nan, "float32") if want_sd else None
    centre = np.float64(np.nanmedian(arr[::16, ::16]))
    band = 400
    for r0 in range(0, arr.shape[0], band):
        r1 = min(arr.shape[0], r0 + band)
        a0, a1 = max(0, r0 - ry), min(arr.shape[0], r1 + ry)
        lat_mid = t.f + t.e * (r0 + r1) / 2
        dx_km = t.a * 111.32 * np.cos(np.radians(lat_mid))
        rx = int(np.ceil(radius_km / dx_km))
        yy, xx = np.mgrid[-ry:ry + 1, -rx:rx + 1]
        ker = (((yy * dy_km) ** 2 + (xx * dx_km) ** 2) <= radius_km ** 2).astype("float64")
        sub = arr[a0:a1].astype("float64") - centre
        ok = np.isfinite(sub)
        sub[~ok] = 0.0
        sl = slice(r0 - a0, r0 - a0 + (r1 - r0))
        cnt = signal.oaconvolve(ok.astype("float64"), ker, mode="same")[sl]
        s1 = signal.oaconvolve(sub, ker, mode="same")[sl]
        good = cnt >= min_share * ker.sum()
        cnt = np.where(good, cnt, np.nan)
        m = s1 / cnt
        mean[r0:r1] = m + centre
        if want_sd:
            s2 = signal.oaconvolve(sub * sub, ker, mode="same")[sl]
            sd[r0:r1] = np.sqrt(np.maximum(s2 / cnt - m * m, 0.0))
    return (mean, sd) if want_sd else mean


def _gradient(arr, t):
    """Horizontal gradient magnitude per km (central differences)."""
    lat = t.f + t.e * (np.arange(arr.shape[0]) + 0.5)
    dx_km = (t.a * 111.32 * np.cos(np.radians(lat)))[:, None]
    gy, gx = np.gradient(arr.astype("float64"))
    return np.hypot(gy / (-t.e * KM_PER_DEG), gx / dx_km).astype("float32")


def _thin(arr, t, k):
    """Keep every k-th cell of a smooth raster (it is sampled bilinearly afterwards)."""
    return arr[::k, ::k], Affine(t.a * k, 0, t.c - t.a * (k - 1) / 2, 0, t.e * k, t.f - t.e * (k - 1) / 2)


def _derive(name, arr, t, fine, texture):
    """fine: add 1 km mean. texture: add 5 km standard deviation and gradient."""
    todo = [f"{name}_5k"] + ([f"{name}_1k"] if fine else []) + ([f"{name}_sd5k", f"{name}_grad"] if texture else [])
    if all((DIR / f"d_{n}.tif").exists() for n in todo):
        return
    _log(f"deriving {todo}")
    res_km = -t.e * KM_PER_DEG
    if fine:
        _write_tif(DIR / f"d_{name}_1k.tif", *_thin(_focal(arr, t, 1.0), t, 2 if res_km < 0.3 else 1))
    k5 = max(1, int(round(1.0 / res_km)))
    if texture:
        m, s = _focal(arr, t, 5.0, want_sd=True)
        _write_tif(DIR / f"d_{name}_sd5k.tif", *_thin(s, t, k5))
        _write_tif(DIR / f"d_{name}_grad.tif", _gradient(arr, t), t)
    else:
        m = _focal(arr, t, 5.0)
    _write_tif(DIR / f"d_{name}_5k.tif", *_thin(m, t, k5))


def build():
    """Download what is missing, then make the neighbourhood rasters. Safe to call again."""
    if (DIR / "built.ok").exists():
        return
    download()
    rad = {}
    for name in ("k", "th", "u"):
        a, t = _read_tif(DIR / f"raw_{name}.tif")
        lo, hi = NCI_LAYERS[name][4]
        a = np.clip(a, lo, hi)  # filtered grids keep small negative noise and a few wild cells
        _write_tif(DIR / f"pt_{name}.tif", a, t)
        _derive(name, a, t, fine=True, texture=False)
        rad[name] = a
    dose = 13.078 * rad["k"] + 5.675 * rad["u"] + 2.494 * rad["th"]
    _write_tif(DIR / "pt_dose.tif", dose, t)
    _derive("dose", dose, t, fine=True, texture=False)
    del rad, dose
    a, t = _read_tif(DIR / "raw_wii.tif")
    _derive("wii", a, t, fine=True, texture=False)
    a, t = _read_tif(DIR / "raw_tmi.tif")
    _derive("tmi", a, t, fine=True, texture=True)
    a, t = _read_tif(DIR / "raw_mag1vd.tif")
    _derive("mag1vd", a, t, fine=True, texture=True)
    for name in ("boug", "iso"):
        a, t = _read_tif(DIR / f"raw_{name}.tif")
        _derive(name, a, t, fine=False, texture=True)
    (DIR / "built.ok").write_text(time.strftime("%Y-%m-%d %H:%M:%S"))


# ---------------------------------------------------------------- sampling

def _pick(path, lon, lat, smooth):
    """Value of the cell under each point (smooth=False) or gap-aware bilinear value (smooth=True)."""
    a, t = _read_tif(path)
    h, w = a.shape
    x = (lon - t.c) / t.a - 0.5
    y = (lat - t.f) / t.e - 0.5
    out = np.full(lon.shape, np.nan, "float32")
    inside = np.isfinite(x) & np.isfinite(y) & (x > -0.5) & (y > -0.5) & (x < w - 0.5) & (y < h - 0.5)
    if not smooth:
        out[inside] = a[np.rint(y[inside]).astype(int), np.rint(x[inside]).astype(int)]
        return out
    x, y = np.clip(x[inside], 0, w - 1), np.clip(y[inside], 0, h - 1)
    x0, y0 = np.minimum(x.astype(int), w - 2), np.minimum(y.astype(int), h - 2)
    fx, fy = x - x0, y - y0
    num, den = np.zeros(x.shape), np.zeros(x.shape)
    for dy_, dx_, wt in ((0, 0, (1 - fy) * (1 - fx)), (0, 1, (1 - fy) * fx), (1, 0, fy * (1 - fx)), (1, 1, fy * fx)):
        v = a[y0 + dy_, x0 + dx_].astype("float64")
        ok = np.isfinite(v)
        num += np.where(ok, v * wt, 0.0)
        den += np.where(ok, wt, 0.0)
    out[inside] = np.where(den > 0.25, num / np.where(den > 0, den, 1), np.nan)
    return out


def sample(lon, lat):
    """lon, lat: numpy arrays in WGS84 degrees. Returns a pandas DataFrame, one row per point, same order."""
    build()
    lon, lat = np.asarray(lon, "float64"), np.asarray(lat, "float64")
    df = {}
    for name in ("k", "th", "u", "dose"):
        df[f"gp_{name}"] = _pick(DIR / f"pt_{name}.tif", lon, lat, False)
        df[f"gp_{name}_1k"] = _pick(DIR / f"d_{name}_1k.tif", lon, lat, True)
        df[f"gp_{name}_5k"] = _pick(DIR / f"d_{name}_5k.tif", lon, lat, True)
    for name in ("tmi", "mag1vd"):
        df[f"gp_{name}"] = _pick(DIR / f"raw_{name}.tif", lon, lat, False)
        for suf in ("1k", "5k", "sd5k"):
            df[f"gp_{name}_{suf}"] = _pick(DIR / f"d_{name}_{suf}.tif", lon, lat, True)
        df[f"gp_{name}_grad"] = _pick(DIR / f"d_{name}_grad.tif", lon, lat, False)
    for name in ("boug", "iso"):
        df[f"gp_{name}"] = _pick(DIR / f"raw_{name}.tif", lon, lat, True)
        for suf in ("5k", "sd5k", "grad"):
            df[f"gp_{name}_{suf}"] = _pick(DIR / f"d_{name}_{suf}.tif", lon, lat, True)
    df["gp_wii"] = _pick(DIR / "raw_wii.tif", lon, lat, False)
    df["gp_wii_1k"] = _pick(DIR / "d_wii_1k.tif", lon, lat, True)
    df["gp_wii_5k"] = _pick(DIR / "d_wii_5k.tif", lon, lat, True)
    return pd.DataFrame(df).astype("float32")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "download":
        download(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6)
        sys.exit()
    p = pd.read_csv(common.CACHE / "probe_points.csv")
    t0 = time.time()
    d = sample(p["lon"].values, p["lat"].values)
    print(f"{len(d)} points, {d.shape[1]} columns, {time.time() - t0:.1f} s")
    land = np.isfinite(d["gp_wii"].values)
    print(f"{'column':18s} {'finite':>7s} {'on land':>8s} {'min':>10s} {'median':>10s} {'max':>10s}")
    for c in d.columns:
        v = d[c].values
        f = np.isfinite(v)
        print(f"{c:18s} {f.mean():7.1%} {f[land].mean():8.1%} {np.nanmin(v):10.3f} {np.nanmedian(v):10.3f} {np.nanmax(v):10.3f}")
