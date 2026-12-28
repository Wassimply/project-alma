"""Mapped geology of South Australia as model inputs (ALMA Study 06), prefix ``geo_``.

Layers (all open, no login; everything is cached under data/cache/arid/geology/)
---------------------------------------------------------------------------------
1. SA surface geology 1:100,000, "100K Geology - surface geology" (SARIG record mesac1026),
   Geological Survey of South Australia, Department for Energy and Mining. CC BY 4.0.
   https://catalog.sarig.sa.gov.au/dataset/mesac1026
   Taken from the SARIG GeoServer layer ``geology:_100k_geology__visible_500k__mapunit`` (251,738 polygons):
   - attributes, full text, no geometry: WFS https://services.sarig.sa.gov.au/vector/wfs (CSV, paged, count checked);
   - geometry: WMS https://services.sarig.sa.gov.au/vector/geology/wms rendered by the server in EPSG:3577 at
     25 m per pixel, antialiasing off, with a one-rule SLD that writes the polygon's ``gl_code`` (the survey's
     unique map-unit number) into the pixel colour (decimal digits as hex digits), so the image decodes without
     loss to a unit code per 25 m cell. The published shapefile (397 MB,
     https://data.sarig.sa.gov.au/Map/Download/layerDownload?layeId=700&formatLovId=20) is the same layer; it
     was not used because the server delivers it at about 30 kB/s and its DBF cuts descriptions at 254 characters.
   Native scale 1:100,000 (line accuracy roughly 50 to 100 m). The layer is statewide (see coverage.json), so
   the two maps below matter only as a second and third legend and for the few coast and lake-edge points.
2. Surface Geology of Australia 1:1,000,000 (2012 edition), Geoscience Australia. CC BY 4.0.
   https://services.ga.gov.au/gis/rest/services/GA_Surface_Geology/MapServer  layer 10 (unit polygons,
   lithostratigraphy) and layer 7 (faults), clipped to the SA box by an envelope query, paged by object id,
   geometry generalised by the server to 0.0005 degrees (about 50 m). Statewide fallback map.
3. SA surface geology 1:2,000,000, "2M Geology - surface geology" (SARIG mesac1050). CC BY 4.0.
   Polygons: https://data.sarig.sa.gov.au/Map/Download/layerDownload?layeId=317&formatLovId=20 (shapefile);
   full-length text from WFS layer ``geology:_2m_geology__visible_5m``. Second statewide map.
4. Linear structures (faults, shears, dykes, fold axes ...):
   "100K Geology - linear structures" (SARIG mesac381, layeId=325) and "2M Geology - linear structures"
   (SARIG mesac419, layeId=320), shapefiles, CC BY 4.0; Geoscience Australia 1:1M faults (layer 7 above).
5. Solid geology faults interpreted beneath cover (SARIG mesac656, mesac71, mesac759, mesac581; WFS layers
   ``geology:archaean___early_mesoproterozoic_faults``, ``middle_mesoproterozoic_faults``,
   ``late_mesoproterozoic_faults``, ``neoproterozoic___ordovician_faults``). CC BY 4.0. About 1:2M.
6. Geological provinces of South Australia, seven time slices (SARIG mesac354 Cainozoic, mesac269 Jurassic to
   Cretaceous, mesac1070 Late Carboniferous to Triassic, mesac259 Cambrian to late Carboniferous, mesac518
   Neoproterozoic, mesac1073 Middle to late Mesoproterozoic, mesac394 Archaean to early Mesoproterozoic),
   WFS layers ``geology:cainozoic`` ... ``geology:archaean_to_early_mesoproterozoic`` (the shapefile downloads
   carry no province name), CC BY 4.0, about 1:2M. The Great Artesian Basin inside South Australia is taken
   as the Eromanga Basin polygon of the Jurassic to Cretaceous slice.
7. Tertiary and Mesozoic palaeodrainage (palaeochannel) sediments (SARIG WFS layers ``geology:palaeogene_sediments``,
   ``neogene_or_undifferentiated_tertiary_sediments``, ``mesozoic_sediments``, ``inverted_palaeochannel_sediments``),
   CC BY 4.0, about 1:2M. A geological interpretation, not a bore-yield product.

Left out: SARIG "Depth to crystalline basement" package (mesac24568): interpolated from drillhole intercepts
(which include water wells), so it breaks the no-borehole rule; 273 MB.

Columns returned by ``sample(lon, lat)``
----------------------------------------
text : geo_unit (map-unit code from the finest map at the point: 100K where mapped, else GA 1M, else SA 2M),
       geo_unit_src ('100k' | '1m' | '2m' | ''), geo_unit100k, geo_unit1m, geo_unit2m,
       geo_province (youngest geological province at the point), geo_prov_cz, geo_prov_jk, geo_prov_pt,
       geo_prov_pz, geo_prov_np, geo_prov_mp, geo_prov_ar (province per time slice, '' if none)
float32 (NaN at sea / outside the maps):
       geo_has100k (1 where the 1:100,000 map has a unit), geo_fault_m (metres to the nearest mapped fault,
       shear, mylonite or breccia zone on any surface map: 100K + 2M + GA 1M), geo_fault1m_m (same, Geoscience
       Australia 1:1M faults only: even detail statewide), geo_frac_m (nearest fault, joint pattern, lineament,
       dyke or vein), geo_pchan_m (nearest palaeochannel trace of the 100K map), geo_karst_m (nearest karst
       formation or sinkhole of the 100K map; mapped almost only on the Nullarbor, so a weak signal elsewhere),
       geo_sfault_m (nearest interpreted solid-geology fault), geo_gab_in (1 inside the Eromanga = Great
       Artesian Basin), geo_gab_edge_m (metres to the basin edge, state border excluded), geo_gab_signed_m
       (negative inside), geo_nbasin (number of stacked sedimentary provinces, Cainozoic to Neoproterozoic
       slices), geo_palaeo_in, geo_palaeo_m (metres to the nearest mapped palaeochannel sediment, 0 inside).
Distances are plain metres (no log). The meaning of each line symbol is in lines_summary.json.
Check made on 2026-12-28: at 150 land probe points the 25 m raster gave the same unit as an exact
point-in-polygon query on the WFS layer in 148 cases (the other two lie within one cell of a contact); per-unit
raster area matches polygon area (median ratio 1.00), and tile seams show no excess of unit changes.

Rasters for neighbourhood shares (EPSG:3577, north-up, cell (row, col) covers
x = X0 + col*cell .. +cell, y = Y0 - row*cell .. -cell, with X0 = -320000, Y0 = -2790000)
-----------------------------------------------------------------------------------------
- ``units_100m.npz``  (np.savez_compressed): ``codes`` uint16 (14336 rows x 12288 cols, 100 m cells), the finest
  map available per cell (100K, else GA 1M, else SA 2M); 0 = no unit (sea, outside). ``labels`` (index = code,
  the unit code text, labels[0] = ''; the labels 'water' and 'void' exist but never occur), ``label_map`` ('100k' | '1m' | '2m' per label), ``label_key`` (the key of
  the row in units.csv: gl_code for SARIG maps, mapsymbol for GA), ``x0``, ``y0``, ``cell``, ``crs``.
  The 100 m cell takes the 25 m pixel at offset (2, 2) of its 4 x 4 block for the 100K map. Outside South
  Australia (neighbouring states inside the grid) the cells carry Geoscience Australia 1M units.
- ``ga1m_100m.tif``, ``sa2m_100m.tif``: one statewide map each, uint16 index into ga1m_labels.json / sa2m_labels.json.
- ``geo100k_25m.tif``: the 1:100,000 map, uint16 index into geo100k_labels.json, 25 m cells, same origin.
- ``units.csv``: one row per distinct unit per map with every text field the sources publish.
"""

import concurrent.futures as cf
import io
import json
import sys
import time
import warnings
import zipfile

import numpy as np
import pandas as pd
import requests
from pyproj import Transformer

from common import CACHE, ROOT

PKG = CACHE / "packages"  # shapely lives here (pip install --target), appended so the venv's numpy wins
if str(PKG) not in sys.path:
    sys.path.append(str(PKG))

G = CACHE / "geology"
RAW = G / "raw"
UA = {"User-Agent": "research-client"}
WFS = "https://services.sarig.sa.gov.au/vector/wfs"
WMS = "https://services.sarig.sa.gov.au/vector/geology/wms"
SARIG_ZIP = "https://data.sarig.sa.gov.au/Map/Download/layerDownload?layeId={}&formatLovId=20"
GA = "https://services.ga.gov.au/gis/rest/services/GA_Surface_Geology/MapServer"
BOX = (128.9, -38.3, 141.1, -25.9)

X0, Y0 = -320000.0, -2790000.0  # top-left corner, EPSG:3577
TILE, PX = 2048, 25.0  # WMS tile: 2048 px of 25 m = 51.2 km
NTX, NTY = 24, 28
W25, H25 = NTX * TILE, NTY * TILE
CELL = 100.0
W100, H100 = W25 // 4, H25 // 4
L100K = "geology:_100k_geology__visible_500k__mapunit"
L2M = "geology:_2m_geology__visible_5m"
ZIPS = {
    "sa_2m_surface_geology": 317,
    "sa_100k_linear_structures": 325,
    "sa_2m_linear_structures": 320,
}
SLICES = [  # youngest first: column suffix, SARIG WFS layer (the shapefile downloads carry no province name)
    ("cz", "geology:cainozoic"),
    ("jk", "geology:jurassic_to_cretaceous"),
    ("pt", "geology:late_carboniferous_to_triassic"),
    ("pz", "geology:cambrian_to_late_carboniferous"),
    ("np", "geology:neoproterozoic"),
    ("mp", "geology:middle_to_late_mesoproterozoic"),
    ("ar", "geology:archaean_to_early_mesoproterozoic"),
]
SOLID_FAULTS = [
    "geology:archaean___early_mesoproterozoic_faults",
    "geology:middle_mesoproterozoic_faults",
    "geology:late_mesoproterozoic_faults",
    "geology:neoproterozoic___ordovician_faults",
]
PALAEO = [
    "geology:palaeogene_sediments",
    "geology:neogene_or_undifferentiated_tertiary_sediments",
    "geology:mesozoic_sediments",
    "geology:inverted_palaeochannel_sediments",
]
LINE_SETS = ("fault", "fault1m", "frac", "pchan", "karst", "sfault")
WATER = {"", "water", "void", "sea", "w"}
_T = Transformer.from_crs(4326, 3577, always_xy=True)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- network


def _get(url, params=None, timeout=300, tries=6):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200:
                return r
            err = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            err = repr(e)
        time.sleep(4 + 6 * k)
    raise RuntimeError(f"{url} {params}: {err}")


def _zip(name):
    """SARIG shapefile archive, unpacked into its own folder; returns the .shp path."""
    z = RAW / f"{name}_shp.zip"
    if not z.exists():
        log("download", name)
        r = _get(SARIG_ZIP.format(ZIPS[name]), timeout=1800)
        want = int(r.headers.get("Content-Length", len(r.content)))
        if len(r.content) != want:
            raise RuntimeError(f"{name}: {len(r.content)} of {want} bytes")
        z.with_suffix(".part").write_bytes(r.content)
        z.with_suffix(".part").rename(z)
    d = RAW / name
    if not list(d.glob("*.shp")):
        d.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(z) as f:
            for m in f.namelist():
                if m.lower().endswith((".shp", ".shx", ".dbf", ".prj", ".cpg", ".txt")):
                    (d / m.split("/")[-1]).write_bytes(f.read(m))
    return next(d.glob("*.shp"))


def _hits(layer):
    t = _get(WFS, dict(service="WFS", version="2.0.0", request="GetFeature", typeNames=layer, resultType="hits")).text
    return int(t.split('numberMatched="')[1].split('"')[0])


def _wfs_table(layer, path, page=20000):
    """Attribute table of a WFS layer without geometry, all rows (count verified against the server)."""
    if path.exists():
        return pd.read_csv(path, dtype=str, keep_default_na=False)
    base = dict(service="WFS", version="2.0.0", request="GetFeature", typeNames=layer)
    one = _get(WFS, dict(base, count=1, outputFormat="application/json")).json()
    props = [k for k in one["features"][0]["properties"] if not k.startswith(("lab", "shape_len"))]
    n = _hits(layer)
    parts = []
    for start in range(0, n, page):
        r = _get(WFS, dict(base, count=page, startIndex=start, outputFormat="csv", propertyName=",".join(props)))
        r.encoding = "utf-8"
        parts.append(pd.read_csv(io.StringIO(r.text), dtype=str, keep_default_na=False))
        log(layer, "rows", start + len(parts[-1]), "of", n)
    t = pd.concat(parts, ignore_index=True)
    if len(t) != n or t["FID"].nunique() != n:
        raise RuntimeError(f"{layer}: {len(t)} rows, {t['FID'].nunique()} distinct, server says {n}")
    t.to_csv(path, index=False)
    return t


def _wfs_geojson(layer, path, page=2000):
    """All features of a small WFS layer as GeoJSON (lon/lat), count verified."""
    if path.exists():
        return json.loads(path.read_text())
    base = dict(service="WFS", version="2.0.0", request="GetFeature", typeNames=layer, outputFormat="application/json")
    n = _hits(layer)
    feats = {}
    for start in range(0, n, page):
        for f in _get(WFS, dict(base, count=page, startIndex=start)).json()["features"]:
            feats[f["id"]] = f
    if len(feats) != n:
        raise RuntimeError(f"{layer}: {len(feats)} features, server says {n}")
    out = list(feats.values())
    path.write_text(json.dumps(out))
    log(layer, len(out), "features")
    return out


def _ga_layer(layer, path, page=250, simplify="0.0005"):
    """All features of a Geoscience Australia layer in the SA box as GeoJSON, paged by object id."""
    if path.exists():
        return json.loads(path.read_text())
    q = dict(
        where="1=1",
        geometry=",".join(map(str, BOX)),
        geometryType="esriGeometryEnvelope",
        inSR=4326,
        spatialRel="esriSpatialRelIntersects",
    )
    n = _get(f"{GA}/{layer}/query", dict(q, returnCountOnly="true", f="json")).json()["count"]

    def one(start):
        d = _get(
            f"{GA}/{layer}/query",
            dict(q, outFields="*", outSR=4326, geometryPrecision=4, maxAllowableOffset=simplify,
                 orderByFields="objectid", resultOffset=start, resultRecordCount=page, f="geojson"),
        ).json()
        if "features" not in d:
            raise RuntimeError(f"GA layer {layer} offset {start}: {str(d)[:300]}")
        return d["features"]

    feats = {}
    with cf.ThreadPoolExecutor(4) as pool:
        for fs in pool.map(one, range(0, n, page)):
            for f in fs:
                feats[f["properties"]["objectid"]] = f
            log("GA layer", layer, len(feats), "of", n)
    if len(feats) != n:
        raise RuntimeError(f"GA layer {layer}: {len(feats)} features, server says {n}")
    out = list(feats.values())
    path.write_text(json.dumps(out))
    return out


# ---------------------------------------------------------------- geometry helpers


def _albers(geoms):
    import shapely

    def f(xy):
        x, y = _T.transform(xy[:, 0], xy[:, 1])
        return np.column_stack([x, y])

    return shapely.transform(geoms, f)


def _shapes(features):
    """GeoJSON features (lon/lat) -> valid shapely geometries in EPSG:3577 (None where empty)."""
    import shapely
    from shapely.geometry import shape

    g = np.array([shape(f["geometry"]) if f.get("geometry") else None for f in features], dtype=object)
    ok = np.array([x is not None and not x.is_empty for x in g])
    out = np.full(len(g), None, dtype=object)
    out[ok] = _albers(g[ok])
    return out


def _read_shp(path):
    """Shapefile -> (list of attribute dicts, shapely geometries in EPSG:3577)."""
    import shapefile
    from shapely.geometry import shape

    r = shapefile.Reader(str(path), encoding="latin-1")
    recs = [x.as_dict() for x in r.records()]
    geoms = []
    for s in r.shapes():
        try:
            geoms.append(shape(s.__geo_interface__) if s.shapeType != 0 else None)
        except Exception:
            geoms.append(None)
    g = np.array(geoms, dtype=object)
    ok = np.array([x is not None and not x.is_empty for x in g])
    out = np.full(len(g), None, dtype=object)
    out[ok] = _albers(g[ok])
    return recs, out


def _transform100():
    from rasterio.transform import from_origin

    return from_origin(X0, Y0, CELL, CELL)


def _burn(geoms, values):
    """Polygons -> uint16 100 m grid; larger polygons first so that small ones are not hidden."""
    from rasterio.features import rasterize

    order = np.argsort([-g.area for g in geoms])
    return rasterize(
        ((geoms[i], int(values[i])) for i in order),
        out_shape=(H100, W100), transform=_transform100(), fill=0, dtype="uint16",
    )


def _write_tif(path, arr, cell):
    import rasterio
    from rasterio.transform import from_origin

    with rasterio.open(
        path, "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1, dtype="uint16",
        crs="EPSG:3577", transform=from_origin(X0, Y0, cell, cell), tiled=True, blockxsize=512, blockysize=512,
        compress="deflate", predictor=2, nodata=0,
    ) as ds:
        ds.write(arr, 1)


def _sample_tif(path, x, y):
    """Nearest-cell values of a tiled GeoTIFF at projected points; 0 outside."""
    import rasterio

    out = np.zeros(len(x), dtype=np.int64)
    with rasterio.open(path) as ds:
        cell = ds.transform.a
        col = np.floor((x - ds.transform.c) / cell).astype(np.int64)
        row = np.floor((ds.transform.f - y) / cell).astype(np.int64)
        ok = (col >= 0) & (col < ds.width) & (row >= 0) & (row < ds.height) & np.isfinite(x) & np.isfinite(y)
        idx = np.nonzero(ok)[0]
        blk = (row[idx] // 512) * 100000 + col[idx] // 512
        order = np.argsort(blk, kind="stable")
        idx, blk = idx[order], blk[order]
        cuts = np.nonzero(np.diff(blk))[0] + 1
        for part in np.split(idx, cuts):
            r0, c0 = (row[part[0]] // 512) * 512, (col[part[0]] // 512) * 512
            a = ds.read(1, window=((r0, min(r0 + 512, ds.height)), (c0, min(c0 + 512, ds.width))))
            out[part] = a[row[part] - r0, col[part] - c0]
    return out


class Lines:
    """A set of lines in EPSG:3577, cut into short pieces, with nearest-distance queries."""

    def __init__(self, coords, index):
        import shapely

        self.geoms = shapely.linestrings(coords, indices=index)
        self.tree = shapely.STRtree(self.geoms)

    def dist(self, x, y):
        import shapely

        out = np.full(len(x), np.nan, dtype=np.float32)
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.any() and len(self.geoms):
            i, d = self.tree.query_nearest(shapely.points(x[ok], y[ok]), return_distance=True, all_matches=False)
            dd = np.full(ok.sum(), np.nan)
            dd[i[0]] = d
            out[ok] = dd
        return out


def _pieces(geoms, n=32):
    """Shapely lines / polygon boundaries -> (coords, piece index) with at most n vertices per piece."""
    import shapely

    coords, index, k = [], [], 0
    for g in geoms:
        if g is None or g.is_empty:
            continue
        if g.geom_type in ("Polygon", "MultiPolygon"):
            g = g.boundary
        for part in shapely.get_parts(g):
            c = shapely.get_coordinates(part)
            for s in range(0, len(c) - 1, n - 1):
                seg = c[s : s + n]
                if len(seg) >= 2:
                    coords.append(seg)
                    index.append(np.full(len(seg), k))
                    k += 1
    if not coords:
        return np.zeros((0, 2)), np.zeros(0, dtype=np.int64)
    return np.vstack(coords), np.concatenate(index)


# ---------------------------------------------------------------- build steps


def _sld():
    return (
        '<?xml version="1.0" encoding="UTF-8"?><StyledLayerDescriptor version="1.0.0" '
        'xmlns="http://www.opengis.net/sld" xmlns:ogc="http://www.opengis.net/ogc"><NamedLayer>'
        f"<Name>{L100K}</Name><UserStyle><FeatureTypeStyle><Rule><PolygonSymbolizer><Fill>"
        '<CssParameter name="fill"><ogc:Function name="strConcat"><ogc:Literal>#</ogc:Literal>'
        '<ogc:Function name="numberFormat"><ogc:Literal>000000</ogc:Literal>'
        "<ogc:PropertyName>gl_code</ogc:PropertyName></ogc:Function></ogc:Function></CssParameter>"
        "</Fill></PolygonSymbolizer></Rule></FeatureTypeStyle></UserStyle></NamedLayer></StyledLayerDescriptor>"
    )


def _tile_box(ix, iy):
    x0 = X0 + ix * TILE * PX
    y1 = Y0 - iy * TILE * PX
    return x0, y1 - TILE * PX, x0 + TILE * PX, y1


def _tile_in_sa(ix, iy):
    x0, y0, x1, y1 = _tile_box(ix, iy)
    inv = Transformer.from_crs(3577, 4326, always_xy=True)
    xs = np.linspace(x0, x1, 5)
    ys = np.linspace(y0, y1, 5)
    lon, lat = inv.transform(*np.meshgrid(xs, ys))
    return bool(((lon > 128.95) & (lon < 141.05) & (lat > -38.3) & (lat < -25.95)).any())


def _decode_png(raw):
    import rasterio

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with rasterio.MemoryFile(raw) as m, m.open() as ds:
            a = ds.read()
    if a.shape != (4, TILE, TILE):
        raise RuntimeError(f"tile shape {a.shape}")
    r, g, b = (a[i].astype(np.int32) for i in range(3))
    digits = [r >> 4, r & 15, g >> 4, g & 15, b >> 4, b & 15]
    code = np.zeros(r.shape, dtype=np.int32)
    bad = np.zeros(r.shape, dtype=bool)
    for d in digits:
        code = code * 10 + d
        bad |= d > 9
    solid = a[3] == 255
    if (bad & solid).any() or ((a[3] != 0) & ~solid).any():
        raise RuntimeError("tile has pixels that are not a clean unit code")
    code[~solid] = 0
    return code


def _fetch_tile(job):
    ix, iy = job
    p = RAW / "tiles100k" / f"{ix:02d}_{iy:02d}.png"
    if p.exists():
        return p
    x0, y0, x1, y1 = _tile_box(ix, iy)
    r = _get(
        WMS,
        dict(service="WMS", version="1.1.1", request="GetMap", srs="EPSG:3577", bbox=f"{x0},{y0},{x1},{y1}",
             width=TILE, height=TILE, format="image/png", transparent="true",
             format_options="antialias:none", sld_body=_sld()),
        timeout=600,
    )
    if not r.headers.get("Content-Type", "").startswith("image/png"):
        raise RuntimeError(f"tile {ix},{iy}: {r.text[:300]}")
    _decode_png(r.content)  # refuse a tile that does not decode cleanly
    p.with_suffix(".part").write_bytes(r.content)
    p.with_suffix(".part").rename(p)
    return p


def build_100k():
    """1:100,000 map: attribute table, 25 m code raster, per-unit cell counts."""
    tif, lab = G / "geo100k_25m.tif", G / "geo100k_labels.json"
    if tif.exists() and lab.exists():
        return
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.windows import Window

    att = _wfs_table(L100K, RAW / "attrs_100k.csv")
    gl = np.array(sorted(att["gl_code"].astype(int).unique()))
    (RAW / "tiles100k").mkdir(parents=True, exist_ok=True)
    jobs = [(ix, iy) for iy in range(NTY) for ix in range(NTX) if _tile_in_sa(ix, iy)]
    log("100K tiles", len(jobs))
    with cf.ThreadPoolExecutor(4) as pool:
        for k, _ in enumerate(pool.map(_fetch_tile, jobs)):
            if k % 20 == 0:
                log("tile", k, "of", len(jobs))
    counts = np.zeros(len(gl) + 1, dtype=np.int64)
    small = np.zeros((H100, W100), dtype=np.uint16)
    with rasterio.open(
        tif.with_suffix(".part.tif"), "w", driver="GTiff", height=H25, width=W25, count=1, dtype="uint16",
        crs="EPSG:3577", transform=from_origin(X0, Y0, PX, PX), tiled=True, blockxsize=512, blockysize=512,
        compress="deflate", predictor=2, nodata=0, sparse_ok=True, bigtiff="IF_SAFER",
    ) as ds:
        for ix, iy in jobs:
            code = _decode_png((RAW / "tiles100k" / f"{ix:02d}_{iy:02d}.png").read_bytes())
            pos = np.searchsorted(gl, code)
            pos[pos >= len(gl)] = 0
            known = (gl[pos] == code) & (code > 0)
            if (code[~known] != 0).any():
                raise RuntimeError(f"tile {ix},{iy}: unit codes missing from the attribute table")
            idx = np.where(known, pos + 1, 0).astype(np.uint16)
            counts += np.bincount(idx.ravel(), minlength=len(counts))
            ds.write(idx, 1, window=Window(ix * TILE, iy * TILE, TILE, TILE))
            small[iy * TILE // 4 : (iy + 1) * TILE // 4, ix * TILE // 4 : (ix + 1) * TILE // 4] = idx[2::4, 2::4]
    np.savez_compressed(G / "geo100k_100m.npz", codes=small)
    tif.with_suffix(".part.tif").rename(tif)
    first = att.drop_duplicates("gl_code").set_index(att.drop_duplicates("gl_code")["gl_code"].astype(int))
    lab.write_text(json.dumps({
        "labels": [""] + [first.loc[g, "map_unit"] for g in gl],
        "gl_code": [0] + [int(g) for g in gl],
        "cells_25m": [int(c) for c in counts],
    }))
    log("100K raster written")


def build_ga1m():
    tif, lab = G / "ga1m_100m.tif", G / "ga1m_labels.json"
    if tif.exists() and lab.exists():
        return
    feats = _ga_layer(10, RAW / "ga1m_polygons.json")
    geoms = _shapes(feats)
    keep = np.array([g is not None for g in geoms])
    sym = np.array([f["properties"]["mapsymbol"] or "" for f in feats])
    labels = [""] + sorted(set(sym[keep]) - {""})
    code = {s: i for i, s in enumerate(labels)}
    arr = _burn(geoms[keep], [code[s] for s in sym[keep]])
    _write_tif(tif, arr, CELL)
    lab.write_text(json.dumps({"labels": labels, "cells_100m": np.bincount(arr.ravel(), minlength=len(labels)).tolist()}))
    log("GA 1M raster written", len(labels) - 1, "units")


def build_sa2m():
    tif, lab = G / "sa2m_100m.tif", G / "sa2m_labels.json"
    if tif.exists() and lab.exists():
        return
    recs, geoms = _read_shp(_zip("sa_2m_surface_geology"))
    keep = np.array([g is not None for g in geoms])
    gl = np.array([int(r["gl_code"]) for r in recs])
    codes = sorted(set(gl[keep]))
    att = _wfs_table(L2M, RAW / "attrs_2m.csv")  # the shapefile has no map_unit column
    name = dict(zip(att["gl_code"].astype(int), att["map_unit"]))
    if len(att) != len(recs) or set(name) != set(gl):
        raise RuntimeError("2M shapefile and WFS layer differ")
    code = {g: i + 1 for i, g in enumerate(codes)}
    arr = _burn(geoms[keep], [code[g] for g in gl[keep]])
    _write_tif(tif, arr, CELL)
    lab.write_text(json.dumps({
        "labels": [""] + [name[g] for g in codes],
        "gl_code": [0] + [int(g) for g in codes],
        "cells_100m": np.bincount(arr.ravel(), minlength=len(codes) + 1).tolist(),
    }))
    log("SA 2M raster written", len(codes), "units")


def _is_water(labels):
    return np.array([str(s).strip().lower() in WATER for s in labels])


def build_composite():
    out = G / "units_100m.npz"
    if out.exists():
        return
    import rasterio

    l100 = json.loads((G / "geo100k_labels.json").read_text())
    l1 = json.loads((G / "ga1m_labels.json").read_text())
    l2 = json.loads((G / "sa2m_labels.json").read_text())
    a = np.load(G / "geo100k_100m.npz")["codes"]
    with rasterio.open(G / "ga1m_100m.tif") as ds:
        b = ds.read(1)
    with rasterio.open(G / "sa2m_100m.tif") as ds:
        c = ds.read(1)
    n100, n1 = len(l100["labels"]) - 1, len(l1["labels"]) - 1
    a_ok = ~_is_water(l100["labels"])[a]
    b_ok = ~_is_water(l1["labels"])[b]
    c_ok = ~_is_water(l2["labels"])[c]
    codes = np.where(a_ok, a, np.where(b_ok, b.astype(np.uint32) + n100, np.where(c_ok, c.astype(np.uint32) + n100 + n1, 0)))
    codes = codes.astype(np.uint16)
    labels = [""] + l100["labels"][1:] + l1["labels"][1:] + l2["labels"][1:]
    label_map = [""] + ["100k"] * n100 + ["1m"] * n1 + ["2m"] * (len(l2["labels"]) - 1)
    label_key = [""] + [str(x) for x in l100["gl_code"][1:]] + l1["labels"][1:] + [str(x) for x in l2["gl_code"][1:]]
    np.savez_compressed(
        out, codes=codes, labels=np.array(labels), label_map=np.array(label_map), label_key=np.array(label_key),
        x0=X0, y0=Y0, cell=CELL, crs="EPSG:3577",
    )
    land = codes > 0
    sa = c_ok  # the 2M map stops at the state border and the coast, so its units mark South Australian land
    cov = {
        "cells_with_a_unit_100m": int(land.sum()),
        "sa_land_cells_100m": int(sa.sum()),
        "share_of_sa_land_with_100k_unit": float((a_ok & sa).sum() / sa.sum()),
        "share_of_sa_land_with_ga1m_unit": float((b_ok & sa).sum() / sa.sum()),
        "share_of_grid_units_from_100k": float((a_ok & land).sum() / land.sum()),
        "share_of_grid_units_from_ga1m": float((~a_ok & b_ok).sum() / land.sum()),
        "share_of_grid_units_from_sa2m": float((~a_ok & ~b_ok & c_ok).sum() / land.sum()),
        "note": "cells outside South Australia (neighbouring states inside the grid) carry Geoscience Australia 1M units",
    }
    (G / "coverage.json").write_text(json.dumps(cov, indent=1))
    log("composite written", cov)


# symbols of the SARIG linear-structure layers (meaning from the WFS attribute tables, see lines_summary.json)
SYM_FAULT = {25, 26, 27, 28, 43, 46, 660, 665, 491, 672, 674, 56, 59, 650}  # faults, shear, mylonite, breccia zones
SYM_FRAC = SYM_FAULT | {288, 289, 337, 63, 64, 656}  # plus joint patterns, lineaments, dykes and veins
SYM_PCHAN = {658, 641}  # palaeochannel trace, palaeochannel flow direction
SYM_KARST = {639, 640}  # karst formations, sinkholes


def build_lines():
    out = G / "lines.npz"
    if out.exists():
        return
    sets, summary = {}, {}
    recs_a, g_a = _read_shp(_zip("sa_100k_linear_structures"))
    recs_b, g_b = _read_shp(_zip("sa_2m_linear_structures"))
    s_a = np.array([int(r["symbol"]) for r in recs_a])
    s_b = np.array([int(r["symbol"]) for r in recs_b])
    for tag, layer, sym in (
        ("100k_linear", "geology:_100k_linear_structure__visible_500k", s_a),
        ("2m_linear", "geology:_2m_linear_structure__visible_5m", s_b),
    ):
        t = _wfs_table(layer, RAW / f"attrs_{tag.split('_')[0]}_lines.csv", page=50000)
        if len(t) != len(sym) or sorted(t["symbol"].astype(int)) != sorted(sym):
            raise RuntimeError(f"{tag}: shapefile and WFS layer differ")
        summary[tag] = {f"{k[0]} {k[1]}": int(v) for k, v in t.groupby(["symbol", "description"]).size().items()}
    ga = _ga_layer(7, RAW / "ga1m_faults.json")
    g_ga = _shapes(ga)
    summary["ga1m_faults"] = pd.Series([f["properties"].get("typename") for f in ga]).value_counts().to_dict()
    solid = []
    for layer in SOLID_FAULTS:
        fs = _wfs_geojson(layer, RAW / f"{layer.split(':')[1]}.json")
        solid.append(_fix_axis(_shapes(fs)))
        summary[layer] = len(fs)
    pick = lambda g, sym, keep: list(g[np.isin(sym, list(keep))])
    sets["fault"] = _pieces(pick(g_a, s_a, SYM_FAULT) + pick(g_b, s_b, SYM_FAULT) + list(g_ga))
    sets["fault1m"] = _pieces(list(g_ga))
    sets["frac"] = _pieces(pick(g_a, s_a, SYM_FRAC) + pick(g_b, s_b, SYM_FRAC) + list(g_ga))
    sets["pchan"] = _pieces(pick(g_a, s_a, SYM_PCHAN))
    sets["karst"] = _pieces(pick(g_a, s_a, SYM_KARST))
    sets["sfault"] = _pieces([g for s in solid for g in s])
    np.savez_compressed(out, **{f"{k}_{p}": v[i] for k, v in sets.items() for i, p in enumerate(("xy", "ix"))})
    (G / "lines_summary.json").write_text(json.dumps(summary, indent=1))
    log("lines written", {k: int(v[1].max() + 1) if len(v[1]) else 0 for k, v in sets.items()})


def _fix_axis(geoms):
    """Guard against a server answering latitude first: SA lies at x > 0 in EPSG:3577 only if lon/lat was right."""
    import shapely

    g = [x for x in geoms if x is not None]
    if not g:
        return geoms
    b = shapely.total_bounds(np.array(g, dtype=object))
    if not (-400000 < b[0] < 1000000 and -4400000 < b[1] < -2600000):
        raise RuntimeError(f"unexpected extent {b}: axis order?")
    return geoms


def build_provinces():
    out = G / "provinces.json"
    if out.exists():
        return
    import shapely

    store = {"slices": {}, "palaeo": []}
    for suffix, layer in SLICES:
        fs = _wfs_geojson(layer, RAW / f"prov_{layer.split(':')[1]}.json")
        geoms = _fix_axis(_shapes(fs))
        items = []
        for f, g in zip(fs, geoms):
            if g is None:
                continue
            g = shapely.make_valid(g)
            items.append({"name": (f["properties"].get("name") or "").strip(), "area_km2": g.area / 1e6, "wkb": shapely.to_wkb(g, hex=True)})
        items.sort(key=lambda i: i["area_km2"])  # where provinces overlap, the smaller one names the point
        store["slices"][suffix] = items
        log(layer, [(i["name"], round(i["area_km2"])) for i in items])
    for layer in PALAEO:
        fs = _wfs_geojson(layer, RAW / f"{layer.split(':')[1]}.json")
        for g in _fix_axis(_shapes(fs)):
            if g is not None:
                store["palaeo"].append(shapely.to_wkb(shapely.make_valid(g), hex=True))
    out.write_text(json.dumps(store))


def _desc_first(df, cols):
    """First non-empty value per column."""
    return {c: next((v for v in df[c] if str(v).strip()), "") for c in cols if c in df}


def build_units():
    out = G / "units.csv"
    if out.exists():
        return
    rows = []
    # --- SARIG 100K and 2M
    for tag, layer, raw, labfile, cellkm in (
        ("sa_100k", L100K, "attrs_100k.csv", "geo100k_labels.json", (PX / 1000) ** 2),
        ("sa_2m", L2M, "attrs_2m.csv", "sa2m_labels.json", (CELL / 1000) ** 2),
    ):
        att = _wfs_table(layer, RAW / raw)
        lab = json.loads((G / labfile).read_text())
        cells = dict(zip(lab["gl_code"], lab.get("cells_25m") or lab.get("cells_100m")))
        code_col = "map_unit" if "map_unit" in att else ("map_symbol" if "map_symbol" in att else "main_unit")
        text_cols = [c for c in att.columns if c not in ("FID", "shape_area", "age_color", "symbol", "overprint", "overprint2")]
        main = att.drop_duplicates("main_unit").set_index("main_unit")
        for gl, d in att.groupby("gl_code", sort=False):
            f = _desc_first(d, text_cols)
            code = f.get(code_col) or f.get("main_unit") or ""
            row = {
                "map": tag,
                "unit_code": code,
                "unit_key": gl,
                "unit_name": f.get("stratigraphic_name", ""),
                "age": f.get("age", ""),
                "description": f.get("stratigraphic_description", ""),
                "main_unit": f.get("main_unit", ""),
                "parent_name": f.get("parent_name", ""),
                "parent_symbol": f.get("parent_symbol", ""),
                "province": f.get("province", ""),
                "age_min": " ".join(x for x in (f.get("minmod", ""), f.get("minage", "")) if x),
                "age_max": " ".join(x for x in (f.get("maxmod", ""), f.get("maxage", "")) if x),
                "age_method_min": f.get("minmeth", ""),
                "age_method_max": f.get("maxmeth", ""),
                "gis_code": f.get("gis_code", ""),
                "stratno": f.get("stratno", "") or f.get("strat_no", ""),
                "group_code": f.get("grpcode", ""),
                "n_polygons": len(d),
                "area_km2": round(cells.get(int(gl), 0) * cellkm, 3),
            }
            # "A/B": cover unit A mapped over unit B; the survey's name and description belong to main_unit
            parts = [x for x in code.split("/") if x != f.get("main_unit", "")]
            if "/" in code and parts:
                row["cover_code"] = "/".join(parts)
                row["cover_name"] = " | ".join(main.loc[x, "stratigraphic_name"] for x in parts if x in main.index)
                row["cover_description"] = " | ".join(
                    f"{x}: {main.loc[x, 'stratigraphic_description']}" for x in parts if x in main.index
                )
            rows.append(row)
    # --- Geoscience Australia 1M
    feats = json.loads((RAW / "ga1m_polygons.json").read_text())
    p = pd.DataFrame([f["properties"] for f in feats]).fillna("")
    lab = json.loads((G / "ga1m_labels.json").read_text())
    cells = dict(zip(lab["labels"], lab["cells_100m"]))
    uri = lambda s: str(s).rstrip("/").split("/")[-1]
    for sym, d in p.groupby("mapsymbol", sort=False):
        if not sym:
            continue
        f = _desc_first(d, list(p.columns))
        rows.append({
            "map": "ga_1m",
            "unit_code": sym,
            "unit_key": sym,
            "unit_name": " | ".join(sorted({x for x in d["name"] if x})),
            "age": uri(f.get("repage_uri", "")),
            "description": " | ".join(sorted({x for x in d["descr"] if x})),
            "lithology": " | ".join(sorted({x for x in d["lithology"] if x})),
            "rep_lithology": uri(f.get("replith_uri", "")),
            "geological_history": " | ".join(sorted({x for x in d["geolhist"] if x})),
            "unit_type": f.get("typename", ""),
            "age_min": uri(f.get("yngage_uri", "")),
            "age_max": uri(f.get("oldage_uri", "")),
            "stratno": f.get("stratno", ""),
            "source": " | ".join(sorted({x for x in d["source"] if x}))[:1000],
            "n_polygons": len(d),
            "area_km2": round(cells.get(sym, 0) * (CELL / 1000) ** 2, 3),
        })
    t = pd.DataFrame(rows).fillna("")
    first = ["map", "unit_code", "unit_name", "age", "description", "lithology", "n_polygons", "area_km2"]
    t = t[first + [c for c in t.columns if c not in first]]
    t.to_csv(out, index=False)
    log("units.csv", len(t), "rows", t["map"].value_counts().to_dict())


def build():
    G.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    build_sa2m()
    build_ga1m()
    build_lines()
    build_provinces()
    build_100k()
    build_composite()
    build_units()


# ---------------------------------------------------------------- sampling

_STATE = {}


def _state():
    if _STATE:
        return _STATE
    import shapely

    build()
    z = np.load(G / "lines.npz")
    for k in LINE_SETS:
        _STATE[k] = Lines(z[f"{k}_xy"], z[f"{k}_ix"])
    store = json.loads((G / "provinces.json").read_text())
    _STATE["slices"] = {
        s: ([i["name"] for i in items], shapely.from_wkb([i["wkb"] for i in items]))
        for s, items in store["slices"].items()
    }
    names, geoms = _STATE["slices"]["jk"]
    gab = [g for n, g in zip(names, geoms) if "eromanga" in n.lower()]
    if not gab:
        raise RuntimeError(f"no Eromanga Basin among {names}")
    _STATE["gab"] = shapely.union_all(gab)
    _STATE["gab_edge"] = Lines(*_edge_without_border(_STATE["gab"]))
    pal = shapely.from_wkb(store["palaeo"])
    _STATE["palaeo"] = pal
    _STATE["palaeo_edge"] = Lines(*_pieces(list(pal)))
    for k, f in (("100k", "geo100k_labels.json"), ("1m", "ga1m_labels.json"), ("2m", "sa2m_labels.json")):
        _STATE["lab" + k] = np.array(json.loads((G / f).read_text())["labels"], dtype=object)
    return _STATE


def _edge_without_border(poly):
    """Boundary of a province polygon without the pieces that only follow the state border."""
    import shapely

    inv = Transformer.from_crs(3577, 4326, always_xy=True)
    keep = []
    for part in shapely.get_parts(shapely.boundary(poly)):
        c = shapely.get_coordinates(part)
        lon, lat = inv.transform(c[:, 0], c[:, 1])
        on = (np.abs(lat + 26.0) < 0.01) | (np.abs(lon - 141.0) < 0.01) | (np.abs(lon - 129.0) < 0.01)
        on |= (np.abs(lon - 140.965) < 0.02) & (lat < -33.9)
        seg_ok = ~(on[:-1] & on[1:])
        start = None
        for i, ok in enumerate(seg_ok):
            if ok and start is None:
                start = i
            if (not ok or i == len(seg_ok) - 1) and start is not None:
                end = i + 1 if ok else i
                if end > start:
                    keep.append(shapely.linestrings(c[start : end + 1]))
                start = None
    return _pieces(keep)


def _within(geoms, pts):
    """Index of the first polygon containing each point (-1 if none)."""
    import shapely

    out = np.full(len(pts), -1, dtype=np.int64)
    tree = shapely.STRtree(geoms)
    pi, gi = tree.query(pts, predicate="intersects")
    order = np.argsort(-gi, kind="stable")  # so that the lowest polygon index is written last
    out[pi[order]] = gi[order]
    return out


def sample(lon, lat):
    """lon, lat: numpy arrays in WGS84 degrees. Returns a pandas DataFrame, one row per point, same order."""
    import shapely

    s = _state()
    lon = np.asarray(lon, dtype=float)
    lat = np.asarray(lat, dtype=float)
    x, y = _T.transform(lon, lat)
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    out = pd.DataFrame(index=np.arange(len(lon)))
    u100 = s["lab100k"][_sample_tif(G / "geo100k_25m.tif", x, y)]
    u1 = s["lab1m"][_sample_tif(G / "ga1m_100m.tif", x, y)]
    u2 = s["lab2m"][_sample_tif(G / "sa2m_100m.tif", x, y)]
    ok100, ok1, ok2 = ~_is_water(u100), ~_is_water(u1), ~_is_water(u2)
    land = ok100 | ok1 | ok2
    out["geo_unit"] = np.where(ok100, u100, np.where(ok1, u1, np.where(ok2, u2, "")))
    out["geo_unit_src"] = np.where(ok100, "100k", np.where(ok1, "1m", np.where(ok2, "2m", "")))
    out["geo_unit100k"] = np.where(ok100, u100, "")
    out["geo_unit1m"] = np.where(ok1, u1, "")
    out["geo_unit2m"] = np.where(ok2, u2, "")
    pts = shapely.points(x, y)
    num = {"geo_has100k": ok100.astype(np.float32)}
    for k in LINE_SETS:
        num[f"geo_{k}_m"] = s[k].dist(x, y)
    inside = shapely.contains_xy(s["gab"], x, y)
    edge = s["gab_edge"].dist(x, y)
    num["geo_gab_in"] = inside.astype(np.float32)
    num["geo_gab_edge_m"] = edge
    num["geo_gab_signed_m"] = np.where(inside, -edge, edge).astype(np.float32)
    nbasin = np.zeros(len(x), dtype=np.float32)
    prov = np.full(len(x), "", dtype=object)
    for suffix, _ in SLICES:
        names, geoms = s["slices"][suffix]
        hit = _within(geoms, pts)
        nm = np.where(hit >= 0, np.array(names + [""], dtype=object)[hit], "")
        nm = np.where(land, nm, "")
        out[f"geo_prov_{suffix}"] = nm
        prov = np.where((prov == "") & (nm != ""), nm, prov)
        if suffix in ("cz", "jk", "pt", "pz", "np"):
            nbasin += nm != ""
    out.insert(5, "geo_province", prov)
    num["geo_nbasin"] = nbasin
    pin = _within(s["palaeo"], pts) >= 0
    num["geo_palaeo_in"] = pin.astype(np.float32)
    num["geo_palaeo_m"] = np.where(pin, 0.0, s["palaeo_edge"].dist(x, y)).astype(np.float32)
    for k, v in num.items():
        v = np.asarray(v, dtype=np.float32).copy()
        v[~land] = np.nan
        out[k] = v
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        build()
        sys.exit()
    p = pd.read_csv(CACHE / "probe_points.csv")
    t0 = time.time()
    d = sample(p["lon"].to_numpy(), p["lat"].to_numpy())
    print(f"{len(d)} points in {time.time() - t0:.1f} s")
    land = d["geo_unit"] != ""
    print(f"land points {int(land.sum())} of {len(d)}")
    for c in d.columns:
        if d[c].dtype == object:
            v = d[c]
            print(f"{c:18s} filled {np.mean(v != ''):.3f}  on land {np.mean(v[land] != ''):.3f}  distinct {v.nunique()}  top {v[v != ''].value_counts().head(4).to_dict()}")
        else:
            v = d[c].to_numpy()
            f = np.isfinite(v)
            print(f"{c:18s} finite {f.mean():.3f}  on land {f[land.to_numpy()].mean():.3f}  min {np.nanmin(v):.1f}  median {np.nanmedian(v):.1f}  max {np.nanmax(v):.1f}")
