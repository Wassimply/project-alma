"""What can be known about a place before drilling: land shape, drainage, mapped geology, satellite features."""

import concurrent.futures as cf
import csv
import heapq
import os
import subprocess
import warnings
from functools import lru_cache

import numpy as np
import pandas as pd
import rasterio
from numba import njit
from pyproj import Transformer

from common import CACHE, LEFT, TOP

os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="6")
AEF = "https://data.source.coop/tge-labs/aef/v1/annual/aef_index.csv"
SURFACE = ["r", "k", "t", "og", "tm", "lsc", "ls", "pm", "al", "km", "ld", "alf", "h2o"]
GROUPS = {
    "gravel": ["og", "k", "km", "al", "pm", "lb", "b"],
    "till": ["t", "tm", "ta"],
    "clay": ["lsc", "mb"],
    "sand": ["ls", "ld", "d", "s"],
    "rock": ["r"],
}


@lru_cache
def grid(name):
    return np.load(CACHE / name, mmap_mode="r")


def shape(x, y):
    """58 numbers for the form of the land within 300 m, 1, 3 and 8 km."""
    dem, res = grid("dem30.npy"), 30
    height, width = dem.shape
    ci, ri = ((x - LEFT) / res).astype(int), ((TOP - y) / res).astype(int)
    n, f = len(x), {}

    def grab(half, step):
        o = np.arange(-half, half + 1, step)
        a = np.full((n, len(o), len(o)), np.nan, "float32")
        for i in range(n):
            r0, r1, c0, c1 = ri[i] + o[0], ri[i] + o[-1], ci[i] + o[0], ci[i] + o[-1]
            if r0 >= 0 and c0 >= 0 and r1 < height and c1 < width:
                a[i] = dem[r0 : r1 + 1 : step, c0 : c1 + 1 : step]
        return a, np.hypot(*np.meshgrid(o, o)) * res

    near, _ = grab(5, 1)
    z0 = np.nanmean(near[:, 4:7, 4:7], (1, 2))
    gy, gx = np.gradient(near, res, axis=(1, 2))
    f["elev"] = z0
    f["slope"] = np.nanmean(np.hypot(gx, gy)[:, 3:8, 3:8], (1, 2))
    f["rough"] = np.nanstd(near, (1, 2))
    aspect = np.arctan2(np.nanmean(gx, (1, 2)), np.nanmean(gy, (1, 2)))
    f["asp_s"], f["asp_c"] = np.sin(aspect), np.cos(aspect)
    for name, half, step in (
        ("300", 10, 1),
        ("1k", 33, 3),
        ("3k", 100, 8),
        ("8k", 266, 20),
    ):
        a, d = grab(half, step)
        reach = half * res
        rel = np.where(d[None] <= reach, a, np.nan) - z0[:, None, None]
        count = np.maximum(np.isfinite(rel).sum((1, 2)), 1)
        f["tpi" + name] = -np.nanmean(rel, (1, 2))
        f["above_min" + name] = -np.nanmin(rel, (1, 2))
        f["below_max" + name] = np.nanmax(rel, (1, 2))
        f["pct" + name] = (rel < 0).sum((1, 2)) / count
        f["sd" + name] = np.nanstd(rel, (1, 2))
        for t in (5, 15):
            f[f"flat{t}_{name}"] = (abs(rel) < t).sum((1, 2)) / count
        f["lowp" + name] = -np.nanpercentile(rel, 10, axis=(1, 2))
        if name == "300":
            continue
        for t in (20, 60):
            far = reach * 1.3
            f[f"wall{t}_{name}"] = np.nanmin(np.where(rel > t, d[None], far), (1, 2))
            f[f"drop{t}_{name}"] = np.nanmin(np.where(rel < -t, d[None], far), (1, 2))
        lowest = np.where(np.isfinite(rel), rel, 1e9).reshape(n, -1).argmin(1)
        f["low_dist" + name] = d.ravel()[lowest]
        # Valley floors are long and thin: elongation and offset of the low ground.
        m = ((rel < 10) & np.isfinite(rel)).reshape(n, -1).astype("float32")
        oy, ox = np.where(d > -1)
        ox, oy, s = ox - ox.mean(), oy - oy.mean(), m.sum(1) + 1e-6
        mx, my = (m @ ox) / s, (m @ oy) / s
        xx, yy = (m @ ox**2) / s - mx**2, (m @ oy**2) / s - my**2
        xy = (m @ (ox * oy)) / s - mx * my
        f["low_elong" + name] = np.sqrt((xx - yy) ** 2 + 4 * xy**2) / (xx + yy + 1e-6)
        f["low_offset" + name] = np.hypot(mx, my) / half
    return pd.DataFrame(f).astype("float32")


def mapped(x, y):
    """29 numbers from the state's geology, fault and aquifer maps."""
    r, c, f = ((TOP - y) // 60).astype(int), ((x - LEFT) // 60).astype(int), {}
    s = grid("surf.npz")
    labels, a = list(s["lab"]), s["a"]
    for k in SURFACE:
        f["surf_" + k] = a[r, c] == labels.index(k)
    for name, members in GROUPS.items():
        inside = np.isin(a, [labels.index(k) for k in members if k in labels])
        for half in (5, 17):
            o = np.arange(-half, half + 1, 1 if half == 5 else 3)
            v = sum(
                inside[
                    np.clip(r + i, 0, a.shape[0] - 1), np.clip(c + j, 0, a.shape[1] - 1)
                ].astype(int)
                for i in o
                for j in o
            )
            f[f"share_{name}_{half * 60}"] = v / len(o) ** 2
    f["bed"] = grid("bed.npz")["a"][r, c]
    for k in ("high", "mid", "any", "confined", "fault"):
        f["d_" + k] = np.log1p(grid(f"d_{k}.npy")[r, c])
    return pd.DataFrame(f).astype("float32")


@njit
def _flood(z):
    """Priority flood: every cell learns which neighbour its water leaves through."""
    h, w = z.shape
    done = np.zeros((h, w), np.uint8)
    out = np.full(h * w, -1, np.int64)
    fill, order, n = z.copy(), np.empty(h * w, np.int64), 0
    q = [(z[0, 0], 0)]
    done[0, 0] = 1
    for i in range(h):
        for j in (0, w - 1):
            if not done[i, j]:
                done[i, j] = 1
                heapq.heappush(q, (z[i, j], i * w + j))
    for j in range(w):
        for i in (0, h - 1):
            if not done[i, j]:
                done[i, j] = 1
                heapq.heappush(q, (z[i, j], i * w + j))
    while q:
        v, k = heapq.heappop(q)
        order[n] = k
        n += 1
        i, j = k // w, k % w
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                p, r = i + a, j + b
                if (a or b) and 0 <= p < h and 0 <= r < w and not done[p, r]:
                    done[p, r] = 1
                    fill[p, r] = max(z[p, r], v + np.float32(1e-3))
                    out[p * w + r] = k
                    heapq.heappush(q, (fill[p, r], p * w + r))
    return fill, out, order[:n]


@njit
def _gather(out, order):
    a = np.ones(len(out), np.float32)
    for k in order[::-1]:
        if out[k] >= 0:
            a[out[k]] += a[k]
    return a


@njit
def _stream(z, area, out, order, least, w):
    n = len(out)
    base, size = np.empty(n, np.float32), np.zeros(n, np.float32)
    dist = np.zeros(n, np.float32)
    for k in order:
        r = out[k]
        if area[k] >= least or r < 0:
            base[k], size[k] = z[k], area[k]
        else:
            base[k], size[k] = base[r], size[r]
            step = np.hypot(k // w - r // w, k % w - r % w)
            dist[k] = dist[r] + np.float32(90 * step)
    return base, dist, size


def drainage():
    """Height above and distance to streams draining at least 1, 10, 100 and 1,000 km2 (90 m grid)."""
    path = CACHE / "drainage.npz"
    if path.exists():
        return
    z = grid("dem30.npy")
    h, w = z.shape[0] // 3, z.shape[1] // 3
    d = np.nanmean(np.array(z[: h * 3, : w * 3]).reshape(h, 3, w, 3), (1, 3))
    d = np.where(np.isfinite(d), d, -9999).astype("float32")
    fill, out, order = _flood(d)
    area = _gather(out, order)
    r = {"acc": np.log10(area).reshape(h, w), "fill": fill - d}
    for km in (1, 10, 100, 1000):
        base, dist, size = _stream(d.ravel(), area, out, order, km * 1e6 / 8100, w)
        r[f"hand_s{km}"] = (d.ravel() - base).reshape(h, w)
        r[f"dist_s{km}"] = np.log1p(dist).reshape(h, w)
        r[f"area_s{km}"] = np.log10(size + 1).reshape(h, w)
    np.savez(path, **{k: v.astype("float16") for k, v in r.items()})


def streams(x, y):
    drainage()
    g = np.load(CACHE / "drainage.npz")
    r, c = ((TOP - y) // 90).astype(int), ((x - LEFT) // 90).astype(int)
    return pd.DataFrame({"hy_" + k: g[k][r, c].astype("float32") for k in g.files})


def satellite(lon, lat, year="2018"):
    """AlphaEarth annual embedding (64 numbers from a year of satellite images) at 40 m, here and within 240 m."""
    index = CACHE / "aef_index.csv"
    if not index.exists():
        subprocess.run(["curl", "-fsSL", "-m", "120", "-o", str(index), AEF], check=True)
    with index.open() as f:
        tiles = [
            r["path"].split("opendata.source.coop/")[1]
            for r in csv.DictReader(f)
            if r["year"] == year
            and -80.2 < float(r["wgs84_east"])
            and float(r["wgs84_west"]) < -71.5
            and 40.2 < float(r["wgs84_north"])
            and float(r["wgs84_south"]) < 45.3
        ]

    def tile(path):
        url = "/vsicurl/https://data.source.coop/" + path
        with rasterio.open(url, overview_level=1) as s:
            to = Transformer.from_crs(4326, s.crs, always_xy=True)
            x, y = to.transform(lon, lat)
            c = (x - s.transform.c) / s.transform.a
            q = (y - s.transform.f) / s.transform.e
            i = np.where((c >= 7) & (c < s.width - 7) & (q >= 7) & (q < s.height - 7))[0]
            if not len(i):
                return i, None
            a = s.read()
        v = a.astype("float32")
        v = np.sign(v) * (v / 127.5) ** 2
        v[:, a[0] == -128] = np.nan
        c, q = c[i].astype(int), q[i].astype(int)
        around, n = np.zeros((len(i), 64), "float32"), 0
        for dy in range(-6, 7, 2):
            for dx in range(-6, 7, 2):
                z = v[:, q + dy, c + dx].T
                around += np.nan_to_num(z)
                n = n + np.isfinite(z[:, :1])
        return i, np.c_[v[:, q, c].T, around / np.maximum(n, 1)]

    out = np.full((len(lon), 128), np.nan, "float32")
    with cf.ThreadPoolExecutor(8) as p:
        for i, v in p.map(tile, tiles):
            if len(i):
                out[i] = v
    return out


def points(x, y):
    """Terrain, maps and drainage for any points, in the order the models expect."""
    warnings.simplefilter("ignore", RuntimeWarning)
    x, y = np.asarray(x, float), np.asarray(y, float)
    cut = np.array_split(np.arange(len(x)), max(1, len(x) // 2500))
    land = pd.concat([shape(x[i], y[i]) for i in cut], ignore_index=True)
    return pd.concat([land, mapped(x, y), streams(x, y)], axis=1)
