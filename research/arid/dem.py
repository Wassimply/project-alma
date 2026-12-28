"""Copernicus GLO-30 elevation for South Australia on a 30 m Albers grid, and drainage worked out from it.

python dem.py tiles      download the 1-degree tiles (about 7 GB)
python dem.py mosaic     reproject them into one memory-mapped grid
python dem.py drainage   height above and distance to streams on a 90 m grid
"""

import concurrent.futures as cf
import heapq
import json
import subprocess
import sys

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

from common import CACHE, CRS, EAST, NORTH, SOUTH, WEST
from numba import njit

DIR = CACHE / "dem"
DIR.mkdir(exist_ok=True)
RES = 30


def frame():
    """Grid that covers the state with a 12 km margin."""
    to = Transformer.from_crs(4326, CRS, always_xy=True)
    lon = np.r_[np.linspace(WEST, EAST, 50), np.linspace(WEST, EAST, 50), [WEST] * 50, [EAST] * 50]
    lat = np.r_[[SOUTH] * 50, [NORTH] * 50, np.linspace(SOUTH, NORTH, 50), np.linspace(SOUTH, NORTH, 50)]
    x, y = to.transform(lon, lat)
    left, right = np.floor(x.min() / 3000) * 3000 - 12000, np.ceil(x.max() / 3000) * 3000 + 12000
    bottom, top = np.floor(y.min() / 3000) * 3000 - 12000, np.ceil(y.max() / 3000) * 3000 + 12000
    return dict(left=float(left), top=float(top), height=int((top - bottom) // RES), width=int((right - left) // RES))


def names():
    for la in range(26, 40):
        for lo in range(128, 142):
            yield f"Copernicus_DSM_COG_10_S{la:02d}_00_E{lo:03d}_00_DEM"


def tiles():
    def one(n):
        p = DIR / f"{n}.tif"
        if p.exists():
            return n, True
        url = f"https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif"
        r = subprocess.run(["curl", "-fsSL", "--retry", "4", "-m", "900", "-o", str(p) + ".part", url])
        if r.returncode == 0:
            (DIR / f"{n}.tif.part").replace(p)
            return n, True
        return n, False

    with cf.ThreadPoolExecutor(8) as p:
        for n, ok in p.map(one, list(names())):
            print(n, "ok" if ok else "none (open sea?)", flush=True)


def mosaic():
    f = frame()
    (DIR / "frame.json").write_text(json.dumps(f))
    out = np.lib.format.open_memmap(DIR / "dem30.npy", "w+", "float32", (f["height"], f["width"]))
    out[:] = np.nan
    grid = from_origin(f["left"], f["top"], RES, RES)
    to = Transformer.from_crs(4326, CRS, always_xy=True)
    for n in names():
        p = DIR / f"{n}.tif"
        if not p.exists():
            continue
        with rasterio.open(p) as s:
            z, b = s.read(1), s.bounds
            xs, ys = to.transform(
                np.r_[np.linspace(b.left, b.right, 20), np.linspace(b.left, b.right, 20), [b.left] * 20, [b.right] * 20],
                np.r_[[b.bottom] * 20, [b.top] * 20, np.linspace(b.bottom, b.top, 20), np.linspace(b.bottom, b.top, 20)],
            )
            c0 = max(0, int((xs.min() - f["left"]) // RES) - 2)
            c1 = min(f["width"], int((xs.max() - f["left"]) // RES) + 3)
            r0 = max(0, int((f["top"] - ys.max()) // RES) - 2)
            r1 = min(f["height"], int((f["top"] - ys.min()) // RES) + 3)
            if c1 <= c0 or r1 <= r0:
                continue
            t = np.full((r1 - r0, c1 - c0), np.nan, "float32")
            reproject(
                z,
                t,
                src_transform=s.transform,
                src_crs=s.crs,
                dst_transform=from_origin(f["left"] + c0 * RES, f["top"] - r0 * RES, RES, RES),
                dst_crs=f"EPSG:{CRS}",
                resampling=Resampling.bilinear,
                dst_nodata=np.nan,
            )
            k = np.isfinite(t)
            part = out[r0:r1, c0:c1]
            part[k] = t[k]
        print(n, flush=True)
    out.flush()


# The three routines below are copied unchanged from Study 05 (research/landscape/landscape.py).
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
    z = np.load(DIR / "dem30.npy", mmap_mode="r")
    h, w = z.shape[0] // 3, z.shape[1] // 3
    d = np.empty((h, w), "float32")
    for i in range(0, h, 1000):
        a = np.array(z[i * 3 : min(h, i + 1000) * 3, : w * 3])
        d[i : i + 1000] = np.nanmean(a.reshape(-1, 3, w, 3), (1, 3))
    d = np.where(np.isfinite(d), d, -9999).astype("float32")
    fill, out, order = _flood(d)
    area = _gather(out, order)
    r = {"acc": np.log10(area).reshape(h, w), "fill": fill - d}
    for km in (1, 10, 100, 1000):
        base, dist, size = _stream(d.ravel(), area, out, order, km * 1e6 / 8100, w)
        r[f"hand_s{km}"] = (d.ravel() - base).reshape(h, w)
        r[f"dist_s{km}"] = np.log1p(dist).reshape(h, w)
        r[f"area_s{km}"] = np.log10(size + 1).reshape(h, w)
    np.savez(DIR / "drainage.npz", **{k: v.astype("float16") for k, v in r.items()})


if __name__ == "__main__":
    {"tiles": tiles, "mosaic": mosaic, "drainage": drainage}[sys.argv[1]]()
