"""World-wide layers sampled over South Australia (ALMA Study 06, prefix ``wd_``).

Every layer here exists for the whole world, so the same inputs can later be built for
Tunisia and North Africa by changing the box in ``common.py``. Nothing is derived from
bore or well records, with one flagged exception (depth to bedrock, columns ``wd_x_dtb...``).

Layers (publisher, exact URL, licence, native resolution)
---------------------------------------------------------
1. Magnetic anomaly, EMAG2 version 3 (NOAA NCEI, Meyer et al. 2017). US Government work,
   public domain. 2 arc-minutes (about 3.7 km), upward continued to 4 km altitude (gap free).
   The companion "Sealevel" grid has no values over most of the continent and is not used.
   https://www.ngdc.noaa.gov/geomag/data/EMAG2/EMAG2_V3_20170530/EMAG2_V3_20170530_UpCont.tif
   Columns: wd_mag_nt, wd_mag_rough20_nt, wd_mag_hgm_ntkm
2. Gravity, Sandwell and Smith global 1 arc-minute grids version 34.1 (Scripps Institution of
   Oceanography, UC San Diego). Over land the values are EGM2008 (US NGA, public domain),
   whose real resolution is 5 arc-minutes (about 9 km). No formal licence file in the gravity
   folder; distributed openly without login for research use (cite Sandwell et al. 2014).
   https://topex.ucsd.edu/pub/global_grav_1min/grav_34.1.img   free-air anomaly, 0.1 mGal units
   https://topex.ucsd.edu/pub/global_grav_1min/curv_34.1.img   vertical gravity gradient
   Only the cells that cover the box are fetched with HTTP range requests (about 2 MB a grid).
   The Bouguer anomaly is computed here: free-air minus a 2670 kg/m3 slab of the ETOPO 2022
   topography smoothed to the resolution of the gravity (at sea, plus a slab for the water).
   ETOPO 2022 60 arc-second surface grid (NOAA NCEI, public domain):
   https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/60s/60s_surface_elev_gtif/ETOPO_2022_v1_60s_N90W180_surface.tif
   Columns: wd_grav_fa_mgal, wd_grav_boug_mgal, wd_grav_boug_rough20_mgal,
            wd_grav_boug_hgm_mgalkm, wd_grav_vgg_eotvos, wd_grav_vgg_rough20_eotvos
3. Lithology, GLiM v1.0 polygons (Hartmann and Moosdorf 2012, Universitaet Hamburg), CC BY.
   About 1:1,000,000 over Australia (built from the national surface geology map).
   Polygon geodatabase linked from https://www.geo.uni-hamburg.de/en/geologie/forschung/aquatische-geochemie/glim.html
   https://www.dropbox.com/s/9vuowtebp9f1iud/LiMW_GIS%202015.gdb.zip?dl=1
   (the PANGAEA copy, doi:10.1594/PANGAEA.788537, is only a 0.5 degree raster).
   Column: wd_glim (text, first-level class such as "su", "ss", "mt").
4. Permeability and porosity, GLHYMPS 2.0 (Huscroft et al. 2018, Borealis dataverse,
   doi:10.5683/SP2/TTJNIU), CC BY 4.0. Polygons, modelled from lithology and sediment grain
   size, NOT from bores. Fields that the authors derived from the depth-to-bedrock map
   (Transmissi, MEAN, STD) are not used.
   https://borealisdata.ca/api/access/datafile/71909
   Columns: wd_glhymps_logk (log10 of permeability in m2, no permafrost),
            wd_glhymps_logk_sd, wd_glhymps_poros (fraction; missing where the value comes from the
            sediment map), wd_glhymps_gum (1 = from lithology, 2 = from the sediment map GUM)
5. Sediment thickness and Moho depth, CRUST1.0 (Laske et al. 2013, IGPP, UC San Diego),
   1 degree. Openly downloadable, no formal licence text (cite the authors).
   https://igppweb.ucsd.edu/~gabi/crust1/crust1.0.tar.gz
   Columns: wd_crust_sed_km, wd_crust_moho_km
6. Depth to bedrock, Shangguan et al. 2017 (BDTICM, ISRIC SoilGrids 2017 release), 1 km
   aggregate of the 250 m map. Open Database Licence (ODbL, share-alike for databases) as
   for the SoilGrids250m 2017 release.
   WARNING: this product was TRAINED ON BOREHOLE LOGS worldwide, including Australian ones.
   Its columns carry the extra tag ``x`` so they can be kept out of a model.
   https://files.isric.org/soilgrids/former/2017-03-10/aggregated/1km/BDTICM_M_1km_ll.tif
   Columns: wd_x_dtb_m, wd_x_dtb_5k_m
7. Active faults, GEM Global Active Faults database (Styron and Pagani 2020), CC BY-SA 4.0.
   Share-alike: the column carries the tag ``sa`` and must stay out of open releases.
   https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/geojson/gem_active_faults_harmonized.geojson
   Column: wd_sa_gem_fault_m (distance to the nearest mapped fault trace, metres)
8. Rivers, HydroRIVERS v1.0 (Lehner and Grill 2013, HydroSHEDS), free with credit, 15 arc-seconds.
   https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_au_shp.zip  (Australasia tile)
   Columns: wd_riv100_m, wd_riv100_dis_cms, wd_riv10k_m, wd_riv10k_dis_cms (distance in metres
   to the nearest reach with more than 100 / 10,000 km2 upstream, and that reach's modelled
   long-term mean discharge in m3/s). The discharge is a model value (WaterGAP, downscaled) with
   no losses along dry channels: in the Lake Eyre Basin it is several times too high, so read it
   as a ranking of how much water a channel can collect, not as a flow.

Not included: WGM2012 (BGI terms are academic, non-commercial), global water-table models.
"""

import io
import json
import math
import struct
import sys
import tarfile
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

DIR = common.CACHE / "world"
PKG = common.CACHE / "packages"  # pyogrio (reads the GLiM geodatabase); appended, never first
UA = {"User-Agent": "research-client"}
MARGIN = 1.5  # degrees around the study box for gridded layers
SOUTH, WEST = common.SOUTH - MARGIN, common.WEST - MARGIN
NORTH, EAST = common.NORTH + MARGIN, common.EAST + MARGIN
R_EARTH = 6371008.8
GDAL_ENV = dict(GDAL_HTTP_USERAGENT="research-client", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff", GDAL_HTTP_MAX_RETRY="6",
                GDAL_HTTP_RETRY_DELAY="5")

URL_EMAG = "https://www.ngdc.noaa.gov/geomag/data/EMAG2/EMAG2_V3_20170530/EMAG2_V3_20170530_%s.tif"
URL_GRAV = "https://topex.ucsd.edu/pub/global_grav_1min/%s_34.1.img"
URL_ETOPO = ("https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/60s/60s_surface_elev_gtif/"
             "ETOPO_2022_v1_60s_N90W180_surface.tif")
URL_GLIM = "https://www.dropbox.com/s/9vuowtebp9f1iud/LiMW_GIS%202015.gdb.zip?dl=1"
URL_GLHYMPS = "https://borealisdata.ca/api/access/datafile/71909"
URL_CRUST = "https://igppweb.ucsd.edu/~gabi/crust1/crust1.0.tar.gz"
URL_DTB = "https://files.isric.org/soilgrids/former/2017-03-10/aggregated/1km/BDTICM_M_1km_ll.tif"
URL_GEM = ("https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/"
           "geojson/gem_active_faults_harmonized.geojson")
URL_RIVERS = "https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_au_shp.zip"

GLIM_CLASSES = {  # first-level classes of Hartmann and Moosdorf 2012
    "su": "unconsolidated sediments", "ss": "siliciclastic sedimentary", "sm": "mixed sedimentary",
    "sc": "carbonate sedimentary", "py": "pyroclastics", "ev": "evaporites", "mt": "metamorphics",
    "pa": "acid plutonic", "pi": "intermediate plutonic", "pb": "basic plutonic",
    "va": "acid volcanic", "vi": "intermediate volcanic", "vb": "basic volcanic",
    "ig": "ice and glaciers", "wb": "water bodies", "nd": "no data"}


# ----------------------------------------------------------------------------- helpers

def _log(*a):
    print("[src_world]", *a, file=sys.stderr, flush=True)


def _download(url, dest, tries=30):
    """Whole-file download with resume. Skipped when the file is already in the cache."""
    dest = Path(dest)
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    for k in range(tries):
        have = part.stat().st_size if part.exists() else 0
        try:
            with requests.get(url, headers={**UA, "Range": f"bytes={have}-"}, stream=True, timeout=120) as r:
                if r.status_code == 416:
                    break
                r.raise_for_status()
                mode = "ab" if r.status_code == 206 else "wb"
                with open(part, mode) as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            break
        except Exception as e:  # noqa: BLE001
            _log(f"retry {k + 1} for {url.split('/')[-1][:40]}: {type(e).__name__}")
            time.sleep(min(60, 5 * (k + 1)))
    else:
        raise RuntimeError(f"could not download {url}")
    part.rename(dest)
    return dest


def _save_grid(path, bands, lon0, lat0, dlon, dlat, names):
    """bands: list of 2-D float32 arrays, north up; lon0/lat0 = centre of the top-left cell."""
    import rasterio
    from rasterio.transform import from_origin
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".tmp.tif")  # GDAL picks the driver from the extension
    h, w = bands[0].shape
    with rasterio.open(tmp, "w", driver="GTiff", height=h, width=w, count=len(bands), dtype="float32",
                       crs="EPSG:4326", transform=from_origin(lon0 - dlon / 2, lat0 + dlat / 2, dlon, dlat),
                       nodata=np.nan, compress="deflate", predictor=3, tiled=True) as ds:
        for i, (b, n) in enumerate(zip(bands, names), 1):
            ds.write(b.astype("float32"), i)
            ds.set_band_description(i, n)
    tmp.rename(path)


_GRIDS = {}


def _load_grid(path):
    """Returns dict name -> array, plus geometry, cached in memory."""
    key = str(path)
    if key not in _GRIDS:
        import rasterio
        with rasterio.open(path) as ds:
            t = ds.transform
            g = dict(lon0=t.c + t.a / 2, lat0=t.f + t.e / 2, dlon=t.a, dlat=-t.e,
                     bands={n: ds.read(i) for i, n in enumerate(ds.descriptions, 1)})
        _GRIDS[key] = g
    return _GRIDS[key]


def _bilinear(arr, g, lon, lat):
    """Bilinear value at points, ignoring NaN neighbours; NaN outside the grid or with no data."""
    from scipy.ndimage import map_coordinates
    col = (np.asarray(lon, float) - g["lon0"]) / g["dlon"]
    row = (g["lat0"] - np.asarray(lat, float)) / g["dlat"]
    ok = np.isfinite(arr)
    v = map_coordinates(np.where(ok, arr, 0).astype("float64"), [row, col], order=1, mode="nearest")
    w = map_coordinates(ok.astype("float64"), [row, col], order=1, mode="nearest")
    out = np.where(w > 0.25, v / np.maximum(w, 1e-9), np.nan)
    h, wd = arr.shape
    out[(row < -0.5) | (row > h - 0.5) | (col < -0.5) | (col > wd - 0.5)] = np.nan
    return out.astype("float32")


def _cell_km(g, shape):
    """Cell size in km (east-west per row, north-south)."""
    lats = g["lat0"] - np.arange(shape[0]) * g["dlat"]
    return 111.32 * g["dlon"] * np.cos(np.radians(lats)), 110.57 * g["dlat"]


def _window_stat(arr, g, radius_km, stat):
    """Mean or standard deviation in a box of +-radius_km around each cell, NaN aware.

    The east-west half width in cells changes with latitude, so the filter is run once per
    distinct width and the matching rows are taken from each run."""
    from scipy.ndimage import uniform_filter
    kx, ky = _cell_km(g, arr.shape)
    ry = max(1, int(round(radius_km / ky)))
    rx = np.maximum(1, np.round(radius_km / kx).astype(int))
    ok = np.isfinite(arr)
    a = np.where(ok, arr, 0).astype("float64")
    out = np.full(arr.shape, np.nan, "float32")
    for r in np.unique(rx):
        size = (2 * ry + 1, 2 * r + 1)
        n = uniform_filter(ok.astype("float64"), size, mode="nearest")
        m = uniform_filter(a, size, mode="nearest") / np.maximum(n, 1e-9)
        if stat == "std":
            m2 = uniform_filter(a * a, size, mode="nearest") / np.maximum(n, 1e-9)
            m = np.sqrt(np.maximum(m2 - m * m, 0))
        m[n < 0.3] = np.nan
        rows = rx == r
        out[rows] = m[rows]
    return out


def _hgm(arr, g):
    """Horizontal gradient magnitude per km (central differences)."""
    kx, ky = _cell_km(g, arr.shape)
    gy, gx = np.gradient(arr.astype("float64"))
    return np.hypot(gx / kx[:, None], gy / ky).astype("float32")


def _read_lonlat_window(url, south, west, north, east):
    """Window of a remote north-up lon/lat GeoTIFF (grids on 0..360 or -180..180).

    Read in blocks of rows, each retried on its own, because a slow line can cut a reply short.
    Returns array, lon of first column centre, lat of first row centre, dlon, dlat."""
    import rasterio
    from rasterio.errors import RasterioError
    from rasterio.windows import Window
    vsi = "/vsicurl/" + url
    with rasterio.Env(**GDAL_ENV, CPL_VSIL_CURL_NON_CACHED=vsi):
        with rasterio.open(vsi) as ds:
            t, width, height, nod = ds.transform, ds.width, ds.height, ds.nodata
        dlon, dlat = t.a, -t.e
        r0 = max(0, int(math.floor((t.f - north) / dlat + 1e-6)))
        r1 = min(height, int(math.ceil((t.f - south) / dlat - 1e-6)))
        w = west + (width * dlon if west < t.c - 1e-9 else 0)  # move into the grid's own range
        c0 = int(math.floor((w - t.c) / dlon + 1e-6))
        n = int(math.ceil((east - west) / dlon - 1e-6))
        spans, c, left = [], c0, n
        while left > 0:  # two spans if the box crosses the seam of the grid
            c = c % width
            take = min(left, width - c)
            spans.append((c, take))
            c, left = c + take, left - take
        blocks = []
        for ra in range(r0, r1, 128):
            rows = min(128, r1 - ra)
            for k in range(8):
                try:
                    with rasterio.open(vsi) as ds:
                        blocks.append(np.concatenate(
                            [ds.read(1, window=Window(c, ra, take, rows)) for c, take in spans], axis=1))
                    break
                except RasterioError as e:
                    if k == 7:
                        raise
                    _log(f"retry rows {ra}: {str(e)[:60]}")
                    time.sleep(5 * (k + 1))
    arr = np.concatenate(blocks, axis=0).astype("float32")
    arr[(arr == nod) | (np.abs(arr) > 9e4)] = np.nan
    lon0 = t.c + (c0 + 0.5) * dlon
    if lon0 - west > 180:
        lon0 -= 360
    return arr, lon0, t.f - (r0 + 0.5) * dlat, dlon, dlat


def _xyz(lon, lat):
    lo, la = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def _densify(lon, lat, step_m):
    """Adds points along a polyline so that neighbours are at most step_m apart."""
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    if len(lon) < 2:
        return lon, lat
    d = np.hypot((lon[1:] - lon[:-1]) * np.cos(np.radians(lat[:-1])), lat[1:] - lat[:-1]) * 111320.0
    n = np.maximum(1, np.ceil(d / step_m).astype(int))
    seg = np.repeat(np.arange(len(n)), n)
    frac = np.concatenate([np.arange(k) / k for k in n])
    lo = lon[seg] + frac * (lon[seg + 1] - lon[seg])
    la = lat[seg] + frac * (lat[seg + 1] - lat[seg])
    return np.append(lo, lon[-1]), np.append(la, lat[-1])


def _nearest(tree, lon, lat):
    """Great-circle distance in metres to the nearest tree point, and its index."""
    chord, idx = tree.query(_xyz(lon, lat), workers=-1)
    return (2 * R_EARTH * np.arcsin(np.minimum(chord / 2, 1))).astype("float32"), idx


# ----------------------------------------------------------------------------- 1 magnetics

def _emag2():
    path = DIR / "emag2" / "emag2_box.tif"
    if not path.exists():
        _log("EMAG2 UpCont")
        arr, lon0, lat0, dlon, dlat = _read_lonlat_window(URL_EMAG % "UpCont", SOUTH, WEST, NORTH, EAST)
        g = dict(lon0=lon0, lat0=lat0, dlon=dlon, dlat=dlat)
        _save_grid(path, [arr, _window_stat(arr, g, 20, "std"), _hgm(arr, g)], lon0, lat0, dlon, dlat,
                   ["mag", "mag_rough20", "mag_hgm"])
    return _load_grid(path)


# ----------------------------------------------------------------------------- 2 gravity

IMG_COLS, IMG_ROWS = 21600, 17280  # 1 arc-minute spherical Mercator, +-80.738 degrees
IMG_R = IMG_COLS / (2 * math.pi)   # sphere radius in pixels


def _img_row(lat):
    """Fractional row (0 = centre of the northernmost row) of a latitude in a Sandwell img file."""
    y = IMG_R * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))
    return IMG_ROWS / 2 - y - 0.5


def _read_img(url, scale):
    """Box of a Sandwell and Smith Mercator img file, resampled onto a regular 1' lon/lat grid.

    The file is raw big-endian int16, one row after another, so only the columns of the box
    are fetched from each row (about 2 MB instead of 700 MB), 6 requests at a time."""
    from concurrent.futures import ThreadPoolExecutor
    lats = np.arange(math.floor(NORTH * 60) - 0.5, math.floor(SOUTH * 60), -1.0) / 60  # cell centres
    c0, c1 = int(math.floor(WEST * 60)), int(math.ceil(EAST * 60))
    if c0 < 0 or c1 > IMG_COLS:
        raise NotImplementedError("box crosses the Greenwich meridian: fetch two column blocks")
    fr = _img_row(lats)
    r0, r1 = int(math.floor(fr.min())), int(math.ceil(fr.max())) + 1
    cache = DIR / "grav" / (url.split("/")[-1] + f".rows{r0}-{r1}.cols{c0}-{c1}.npy")
    if not cache.exists():
        local = __import__("threading").local()

        def row(r):
            if not hasattr(local, "s"):
                local.s = requests.Session()
            a = (r * IMG_COLS + c0) * 2
            for k in range(8):
                try:
                    q = local.s.get(url, headers={**UA, "Range": f"bytes={a}-{a + (c1 - c0) * 2 - 1}"}, timeout=60)
                    if q.status_code == 206 and len(q.content) == (c1 - c0) * 2:
                        return np.frombuffer(q.content, ">i2")
                except requests.RequestException:
                    pass
                time.sleep(3 * (k + 1))
            raise RuntimeError(f"could not read row {r} of {url}")

        with ThreadPoolExecutor(6) as ex:
            raw = np.stack(list(ex.map(row, range(r0, r1))))
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.save(cache, raw.astype("int16"))
    a = np.load(cache).astype("float32") * scale
    i = np.floor(fr).astype(int)
    f = (fr - i)[:, None].astype("float32")
    out = a[i - r0] * (1 - f) + a[np.minimum(i + 1 - r0, a.shape[0] - 1)] * f
    return out, (c0 + 0.5) / 60, lats[0], 1 / 60, 1 / 60


TOPO_SIGMA_KM = 3.5  # km; the value that leaves least relief-shaped noise in the Bouguer anomaly and its gradient (scanned 0 to 8 km over the Flinders and Mount Lofty Ranges)


def _gravity():
    path = DIR / "grav" / "grav_box.tif"
    if not path.exists():
        from scipy.ndimage import gaussian_filter
        _log("gravity: free-air")
        fa, lon0, lat0, dlon, dlat = _read_img(URL_GRAV % "grav", 0.1)
        _log("gravity: vertical gradient")
        vgg = _read_img(URL_GRAV % "curv", 0.1)[0]
        g = dict(lon0=lon0, lat0=lat0, dlon=dlon, dlat=dlat)
        _log("gravity: ETOPO 2022 topography")
        h, tl0, tla0, tdlon, _ = _read_lonlat_window(
            URL_ETOPO, lat0 - (fa.shape[0] - 0.5) * dlat, lon0 - dlon / 2, lat0 + dlat / 2,
            lon0 + (fa.shape[1] - 0.5) * dlon)
        if h.shape != fa.shape or abs(tl0 - lon0) > 1e-6 or abs(tla0 - lat0) > 1e-6:
            raise RuntimeError(f"ETOPO window {h.shape} does not match gravity {fa.shape}")
        # EGM2008 does not resolve relief finer than about 9 km, so the slab uses topography
        # smoothed to the same scale; otherwise every hill would print through with the wrong sign.
        kx, ky = _cell_km(g, fa.shape)
        hs = gaussian_filter(np.nan_to_num(h), (TOPO_SIGMA_KM / ky, TOPO_SIGMA_KM / float(np.median(kx))),
                             mode="nearest")
        # 2*pi*G*rho = 0.04193 mGal per metre per g/cm3: 2.67 on land, (2.67 - 1.03) for sea water
        boug = fa - np.where(hs >= 0, 0.04193 * 2.67 * hs, 0.04193 * (2.67 - 1.03) * hs)
        _save_grid(path, [fa, boug, _window_stat(boug, g, 20, "std"), _hgm(boug, g), vgg,
                          _window_stat(vgg, g, 20, "std"), h],
                   lon0, lat0, dlon, dlat, ["fa", "boug", "boug_rough20", "boug_hgm", "vgg", "vgg_rough20", "topo"])
    return _load_grid(path)


# ----------------------------------------------------------------------------- 5 crust

def _crust():
    path = DIR / "crust1" / "crust1_global.tif"
    if not path.exists():
        tgz = _download(URL_CRUST, DIR / "crust1" / "crust1.0.tar.gz")
        with tarfile.open(tgz) as t:
            b = np.loadtxt(t.extractfile("crust1.bnds")).reshape(180, 360, 9)  # km, from 89.5N, 179.5W
        sed = b[..., 2] - b[..., 5]     # top of upper sediments minus top of upper crust
        moho = -b[..., 8]               # depth of the Moho below sea level
        _save_grid(path, [sed, moho], -179.5, 89.5, 1.0, 1.0, ["sed_km", "moho_km"])
    return _load_grid(path)


# ----------------------------------------------------------------------------- 6 depth to bedrock

def _dtb():
    path = DIR / "dtb" / "bdticm_1km_box.tif"
    if not path.exists():
        _log("depth to bedrock (1 km)")
        arr, lon0, lat0, dlon, dlat = _read_lonlat_window(URL_DTB, SOUTH, WEST, NORTH, EAST)
        arr[arr < 0] = np.nan
        arr = arr / 100.0  # centimetres to metres
        g = dict(lon0=lon0, lat0=lat0, dlon=dlon, dlat=dlat)
        _save_grid(path, [arr, _window_stat(arr, g, 5, "mean")], lon0, lat0, dlon, dlat, ["dtb_m", "dtb_5k_m"])
    return _load_grid(path)


# ----------------------------------------------------------------------------- 7 faults

_TREES = {}


def _faults():
    if "gem" not in _TREES:
        from scipy.spatial import cKDTree
        path = DIR / "gem" / "gem_fault_points.npy"
        if not path.exists():
            src = _download(URL_GEM, DIR / "gem" / "gem_active_faults_harmonized.geojson")
            lo, la = [], []
            m = 12.0  # faults far outside the box still set the distance for points near its edge
            for f in json.loads(src.read_text())["features"]:
                geom = f["geometry"]
                lines = geom["coordinates"] if geom["type"] == "MultiLineString" else [geom["coordinates"]]
                for line in lines:
                    c = np.asarray(line, float)[:, :2]
                    if (c[:, 0].max() < common.WEST - m or c[:, 0].min() > common.EAST + m
                            or c[:, 1].max() < common.SOUTH - m or c[:, 1].min() > common.NORTH + m):
                        continue
                    x, y = _densify(c[:, 0], c[:, 1], 50)
                    lo.append(x)
                    la.append(y)
            np.save(path, np.column_stack([np.concatenate(lo), np.concatenate(la)]).astype("float64"))
        p = np.load(path)
        _TREES["gem"] = cKDTree(_xyz(p[:, 0], p[:, 1]))
    return _TREES["gem"]


# ----------------------------------------------------------------------------- 8 rivers

def _rivers():
    if "riv" not in _TREES:
        from scipy.spatial import cKDTree
        path = DIR / "hydrorivers" / "reaches_box.npz"
        if not path.exists():
            import shapefile
            zp = _download(URL_RIVERS, DIR / "hydrorivers" / "HydroRIVERS_v10_au_shp.zip")
            _log("HydroRIVERS: reading reaches")
            with zipfile.ZipFile(zp) as z:
                base = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
                sf = shapefile.Reader(shp=io.BytesIO(z.read(base + ".shp")), dbf=io.BytesIO(z.read(base + ".dbf")),
                                      shx=io.BytesIO(z.read(base + ".shx")))
            names = [f[0] for f in sf.fields[1:]]
            iu, idis = names.index("UPLAND_SKM"), names.index("DIS_AV_CMS")
            m = 4.0
            box = (common.WEST - m, common.SOUTH - m, common.EAST + m, common.NORTH + m)
            lo, la, rid, upa, dis = [], [], [], [], []
            for i, rec in enumerate(sf.iterRecords()):
                if rec[iu] < 100:
                    continue
                shp = sf.shape(i)
                b = shp.bbox
                if b[2] < box[0] or b[0] > box[2] or b[3] < box[1] or b[1] > box[3]:
                    continue
                c = np.asarray(shp.points, float)
                x, y = _densify(c[:, 0], c[:, 1], 100)
                lo.append(x)
                la.append(y)
                rid.append(np.full(len(x), len(upa), "int32"))
                upa.append(rec[iu])
                dis.append(rec[idis])
            np.savez_compressed(path, lon=np.concatenate(lo), lat=np.concatenate(la), rid=np.concatenate(rid),
                                upa=np.asarray(upa, "float32"), dis=np.asarray(dis, "float32"))
        d = np.load(path)
        xyz = _xyz(d["lon"], d["lat"])
        big = d["upa"][d["rid"]] >= 10000
        _TREES["riv"] = dict(t100=cKDTree(xyz), rid100=d["rid"], t10k=cKDTree(xyz[big]), rid10k=d["rid"][big],
                             dis=d["dis"])
    return _TREES["riv"]


# ----------------------------------------------------------------------------- polygon maps

def _proj_box(crs, margin=0.3, n=200):
    """Bounds of the study box in a projected CRS (edges are sampled, they are not straight)."""
    from pyproj import Transformer
    s, w_, n_, e = common.SOUTH - margin, common.WEST - margin, common.NORTH + margin, common.EAST + margin
    lo = np.concatenate([np.linspace(w_, e, n), np.full(n, e), np.linspace(e, w_, n), np.full(n, w_)])
    la = np.concatenate([np.full(n, n_), np.linspace(n_, s, n), np.full(n, s), np.linspace(s, n_, n)])
    x, y = Transformer.from_crs(4326, crs, always_xy=True).transform(lo, la)
    return float(np.min(x)), float(np.min(y)), float(np.max(x)), float(np.max(y))


def _burn(shapes, bounds, res, dtype, crs, path):
    """Rasterises (rings, value) pairs on a grid of `res` metres and saves it as a GeoTIFF."""
    import rasterio
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    x0, y0, x1, y1 = bounds
    w_, h = int(math.ceil((x1 - x0) / res)), int(math.ceil((y1 - y0) / res))
    tr = from_origin(x0, y1, res, res)
    # all rings of one map unit go in as one polygon: GDAL fills by the even-odd rule, so
    # holes and separate parts both come out right
    geoms = (({"type": "Polygon", "coordinates": [r.tolist() for r in rings]}, v) for rings, v in shapes)
    arr = rasterize(geoms, out_shape=(h, w_), transform=tr, fill=0, dtype=dtype)
    path = Path(path)
    tmp = path.with_name(path.stem + ".tmp.tif")
    with rasterio.open(tmp, "w", driver="GTiff", height=h, width=w_, count=1, dtype=dtype, crs=crs,
                       transform=tr, compress="deflate", tiled=True) as ds:
        ds.write(arr, 1)
    tmp.rename(path)


_PROJ = {}


def _proj_lookup(path, lon, lat):
    """Value of the cell under each point in a projected integer raster (0 = nothing)."""
    key = str(path)
    if key not in _PROJ:
        import rasterio
        from pyproj import Transformer
        with rasterio.open(path) as ds:
            _PROJ[key] = (ds.read(1), ds.transform, Transformer.from_crs(4326, ds.crs, always_xy=True))
    arr, t, tf = _PROJ[key]
    x, y = tf.transform(np.asarray(lon, float), np.asarray(lat, float))
    col = np.floor((x - t.c) / t.a).astype(int)
    row = np.floor((t.f - y) / -t.e).astype(int)
    ok = (row >= 0) & (row < arr.shape[0]) & (col >= 0) & (col < arr.shape[1])
    out = np.zeros(len(col), arr.dtype)
    out[ok] = arr[row[ok], col[ok]]
    return out


def _wkb_rings(buf):
    """All rings of a WKB Polygon or MultiPolygon as (n, 2) arrays."""
    rings = []

    def geom(pos):
        bo = "<" if buf[pos] == 1 else ">"
        (t,) = struct.unpack_from(bo + "I", buf, pos + 1)
        pos += 5
        dim = 2 + (t // 1000 in (1, 3)) + (t // 1000 in (2, 3))
        t %= 1000
        (n,) = struct.unpack_from(bo + "I", buf, pos)
        pos += 4
        if t == 3:
            for _ in range(n):
                (k,) = struct.unpack_from(bo + "I", buf, pos)
                pos += 4
                rings.append(np.frombuffer(buf, bo + "f8", k * dim, pos).reshape(k, dim)[:, :2])
                pos += k * dim * 8
        elif t in (6, 7):
            for _ in range(n):
                pos = geom(pos)
        else:
            raise ValueError(f"unexpected WKB geometry type {t}")
        return pos

    geom(0)
    return rings


# ----------------------------------------------------------------------------- 3 GLiM

GLIM_CRS = "ESRI:54012"  # World Eckert IV, the native projection of the geodatabase
GLIM_RES = 250.0
_GLIM_EXTRACT = r"""
import sys, glob, numpy as np
sys.path.append(sys.argv[1])
import pyogrio
gdb = glob.glob(sys.argv[2] + "/*.gdb")[0]
bbox = tuple(float(v) for v in sys.argv[4:8])
meta, fids, geom, fields = pyogrio.raw.read(gdb, layer="GLiM_export", bbox=bbox, columns=["xx", "Litho"])
off = np.cumsum([0] + [len(g) for g in geom])
np.savez(sys.argv[3], blob=np.frombuffer(b"".join(geom), "uint8"), off=off,
         xx=np.asarray(fields[list(meta["fields"]).index("xx")], "U8"),
         litho=np.asarray(fields[list(meta["fields"]).index("Litho")], "U16"))
print(len(geom), "polygons")
"""


def _glim():
    d = DIR / "glim"
    path = d / "glim_class_250m.tif"
    codes = sorted(GLIM_CLASSES)
    if not path.exists():
        import subprocess
        gdb = d / "gdb"
        if not gdb.exists():
            zp = _download(URL_GLIM, d / "LiMW_GIS_2015.gdb.zip")
            with zipfile.ZipFile(zp) as z:
                z.extractall(gdb)
        bounds = _proj_box(GLIM_CRS)
        sub = d / "glim_box_polygons.npz"
        if not sub.exists():
            # pyogrio carries its own GDAL; it runs in a separate process so that it never
            # shares one with rasterio's copy
            _log("GLiM: reading polygons in the box")
            tmp = d / "glim_box_polygons.tmp.npz"
            subprocess.run([sys.executable, "-c", _GLIM_EXTRACT, str(PKG), str(gdb), str(tmp)]
                           + [repr(v) for v in bounds], check=True)
            tmp.rename(sub)
        z = np.load(sub)
        blob, off, xx = z["blob"].tobytes(), z["off"], np.char.lower(np.char.strip(z["xx"]))
        unknown = sorted(set(xx) - set(codes))
        if unknown:
            raise RuntimeError(f"GLiM classes not in the legend: {unknown}")
        _log(f"GLiM: rasterising {len(xx)} polygons")
        shapes = ((_wkb_rings(blob[off[i]:off[i + 1]]), codes.index(xx[i]) + 1) for i in range(len(xx)))
        _burn(shapes, bounds, GLIM_RES, "uint8", GLIM_CRS, path)
    return path, codes


# ----------------------------------------------------------------------------- 4 GLHYMPS

GLHYMPS_CRS = "+proj=cea +lat_ts=0 +lon_0=0 +datum=WGS84 +units=m"  # as in GLHYMPS.prj
GLHYMPS_RES = 250.0


def _glhymps_polygons(zp, bounds):
    """Streams the 3.9 GB shapefile inside the zip once and keeps the polygons that touch the box."""
    x0, y0, x1, y1 = bounds
    keep, rings = [], []
    with zipfile.ZipFile(zp) as z, z.open("GLHYMPS.shp") as f:
        f.read(100)
        i = -1
        while True:
            head = f.read(8)
            if len(head) < 8:
                break
            i += 1
            rec = f.read(struct.unpack(">2i", head)[1] * 2)
            (stype,) = struct.unpack_from("<i", rec, 0)
            if stype == 0:
                continue
            if stype not in (5, 15, 25):
                raise ValueError(f"unexpected shape type {stype}")
            bx0, by0, bx1, by1 = struct.unpack_from("<4d", rec, 4)
            if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
                continue
            nparts, npts = struct.unpack_from("<2i", rec, 36)
            parts = list(struct.unpack_from(f"<{nparts}i", rec, 44)) + [npts]
            pts = np.frombuffer(rec, "<f8", npts * 2, 44 + 4 * nparts).reshape(npts, 2)
            keep.append(i)
            rings.append([pts[parts[k]:parts[k + 1]] for k in range(nparts)])
        n = i + 1
    return n, np.asarray(keep), rings


def _glhymps_table(zp, keep, n_shapes):
    """Attributes of the kept records from the 3.1 GB dBase table inside the zip."""
    want = {"logK_Ferr_": "logk", "K_stdev_x1": "logk_sd", "Porosity_x": "poros", "GUM_K": "gum"}
    with zipfile.ZipFile(zp) as z, z.open("GLHYMPS.dbf") as f:
        head = f.read(32)
        nrec, hlen, rlen = struct.unpack_from("<IHH", head, 4)
        if nrec != n_shapes:
            raise RuntimeError(f"GLHYMPS table has {nrec} rows, shapes {n_shapes}")
        desc = f.read(hlen - 32)
        fields, pos = {}, 1
        for k in range(0, len(desc) - 1, 32):
            if desc[k] == 0x0D:
                break
            name = desc[k:k + 11].split(b"\0")[0].decode()
            fields[name] = (pos, desc[k + 16])
            pos += desc[k + 16]
        missing = [k for k in want if k not in fields]
        if missing:
            raise RuntimeError(f"GLHYMPS fields not found: {missing}; table has {list(fields)}")
        out = {v: np.full(len(keep), np.nan, "float32") for v in want.values()}
        chunk, done, j = 2000, 0, 0
        while done < nrec and j < len(keep):
            m = min(chunk, nrec - done)
            buf = f.read(m * rlen)
            while j < len(keep) and keep[j] < done + m:
                o = (keep[j] - done) * rlen
                for name, col in want.items():
                    a, ln = fields[name]
                    txt = buf[o + a:o + a + ln].strip()
                    out[col][j] = float(txt) if txt and txt[0:1] != b"*" else np.nan
                j += 1
            done += m
    return out


def _glhymps():
    d = DIR / "glhymps2"
    path, tab = d / "glhymps_index_250m.tif", d / "glhymps_box_table.npz"
    if not (path.exists() and tab.exists()):
        zp = _download(URL_GLHYMPS, d / "GLHYMPS.zip")
        bounds = _proj_box(GLHYMPS_CRS)
        _log("GLHYMPS: scanning polygons (a few minutes)")
        n, keep, rings = _glhymps_polygons(zp, bounds)
        _log(f"GLHYMPS: {len(keep)} of {n} polygons touch the box; reading their attributes")
        t = _glhymps_table(zp, keep, n)
        _burn(((r, k + 1) for k, r in enumerate(rings)), bounds, GLHYMPS_RES, "int32", GLHYMPS_CRS, path)
        np.savez(tab, **t)
    if "glhymps" not in _TREES:
        _TREES["glhymps"] = dict(np.load(tab))
    return path, _TREES["glhymps"]


# ----------------------------------------------------------------------------- sample

def sample(lon, lat):
    """lon, lat: numpy arrays in WGS84 degrees. Returns a pandas DataFrame, one row per point, same order."""
    lon, lat = np.asarray(lon, float).ravel(), np.asarray(lat, float).ravel()
    out = {}

    g = _emag2()
    out["wd_mag_nt"] = _bilinear(g["bands"]["mag"], g, lon, lat)
    out["wd_mag_rough20_nt"] = _bilinear(g["bands"]["mag_rough20"], g, lon, lat)
    out["wd_mag_hgm_ntkm"] = _bilinear(g["bands"]["mag_hgm"], g, lon, lat)

    g = _gravity()
    for band, col in (("fa", "wd_grav_fa_mgal"), ("boug", "wd_grav_boug_mgal"),
                      ("boug_rough20", "wd_grav_boug_rough20_mgal"), ("boug_hgm", "wd_grav_boug_hgm_mgalkm"),
                      ("vgg", "wd_grav_vgg_eotvos"), ("vgg_rough20", "wd_grav_vgg_rough20_eotvos")):
        out[col] = _bilinear(g["bands"][band], g, lon, lat)

    path, codes = _glim()
    k = _proj_lookup(path, lon, lat)
    names = np.array([""] + codes, dtype=object)
    glim = names[k]
    glim[k == 0] = None
    out["wd_glim"] = glim

    path, t = _glhymps()
    k = _proj_lookup(path, lon, lat)
    hit = k > 0
    logk = np.where(hit, t["logk"][np.maximum(k, 1) - 1], np.nan)
    gum = np.where(hit, t["gum"][np.maximum(k, 1) - 1], np.nan)
    hit &= (gum > 0) & (logk < 0)  # GUM_K = 0 marks polygons without a permeability value
    for col, key, scale in (("wd_glhymps_logk", "logk", 0.01), ("wd_glhymps_logk_sd", "logk_sd", 0.01),
                            ("wd_glhymps_poros", "poros", 0.01), ("wd_glhymps_gum", "gum", 1.0)):
        out[col] = np.where(hit, t[key][np.maximum(k, 1) - 1] * scale, np.nan).astype("float32")
    # polygons taken from the sediment map (GUM_K = 2) carry no porosity: the table holds 0 there
    out["wd_glhymps_poros"][out["wd_glhymps_poros"] <= 0] = np.nan

    g = _crust()
    out["wd_crust_sed_km"] = _bilinear(g["bands"]["sed_km"], g, lon, lat)
    out["wd_crust_moho_km"] = _bilinear(g["bands"]["moho_km"], g, lon, lat)

    g = _dtb()
    out["wd_x_dtb_m"] = _bilinear(g["bands"]["dtb_m"], g, lon, lat)
    out["wd_x_dtb_5k_m"] = _bilinear(g["bands"]["dtb_5k_m"], g, lon, lat)

    out["wd_sa_gem_fault_m"] = _nearest(_faults(), lon, lat)[0]

    r = _rivers()
    d, i = _nearest(r["t100"], lon, lat)
    out["wd_riv100_m"], out["wd_riv100_dis_cms"] = d, r["dis"][r["rid100"][i]]
    d, i = _nearest(r["t10k"], lon, lat)
    out["wd_riv10k_m"], out["wd_riv10k_dis_cms"] = d, r["dis"][r["rid10k"][i]]

    return pd.DataFrame(out)


if __name__ == "__main__":
    p = pd.read_csv(common.CACHE / "probe_points.csv")
    t0 = time.time()
    df = sample(p["lon"].to_numpy(), p["lat"].to_numpy())
    print(f"{len(df)} points, {df.shape[1]} columns, {time.time() - t0:.1f} s")
    print(f"{'column':30s} {'finite':>7s} {'min':>12s} {'median':>12s} {'max':>12s}")
    for c in df.columns:
        v = df[c]
        if v.dtype == object:
            top = v.value_counts().head(6).to_dict()
            print(f"{c:30s} {v.notna().mean():7.3f}   text, most common: {top}")
        else:
            a = v.to_numpy(float)
            f = np.isfinite(a)
            print(f"{c:30s} {f.mean():7.3f} {np.nanmin(a):12.4g} {np.nanmedian(a):12.4g} {np.nanmax(a):12.4g}")
