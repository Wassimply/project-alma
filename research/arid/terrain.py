"""Terrain and drainage numbers at any point, built exactly as in Study 05 (research/landscape/landscape.py)."""

import json
import warnings

import numpy as np
import pandas as pd

from common import CACHE

DIR = CACHE / "dem"
_cache = {}


def dem():
    if "dem" not in _cache:
        _cache["dem"] = np.load(DIR / "dem30.npy", mmap_mode="r")
        _cache["frame"] = json.loads((DIR / "frame.json").read_text())
    return _cache["dem"], _cache["frame"]


def shape(x, y):
    """58 numbers for the form of the land within 300 m, 1, 3 and 8 km."""
    z, fr = dem()
    res = 30
    height, width = z.shape
    ci, ri = ((x - fr["left"]) / res).astype(int), ((fr["top"] - y) / res).astype(int)
    n, f = len(x), {}

    def grab(half, step):
        o = np.arange(-half, half + 1, step)
        a = np.full((n, len(o), len(o)), np.nan, "float32")
        for i in range(n):
            r0, r1, c0, c1 = ri[i] + o[0], ri[i] + o[-1], ci[i] + o[0], ci[i] + o[-1]
            if r0 >= 0 and c0 >= 0 and r1 < height and c1 < width:
                a[i] = z[r0 : r1 + 1 : step, c0 : c1 + 1 : step]
        return a, np.hypot(*np.meshgrid(o, o)) * res

    near, _ = grab(5, 1)
    z0 = np.nanmean(near[:, 4:7, 4:7], (1, 2))
    gy, gx = np.gradient(near, res, axis=(1, 2))
    f["elev"] = z0
    f["slope"] = np.nanmean(np.hypot(gx, gy)[:, 3:8, 3:8], (1, 2))
    f["rough"] = np.nanstd(near, (1, 2))
    aspect = np.arctan2(np.nanmean(gx, (1, 2)), np.nanmean(gy, (1, 2)))
    f["asp_s"], f["asp_c"] = np.sin(aspect), np.cos(aspect)
    for name, half, step in (("300", 10, 1), ("1k", 33, 3), ("3k", 100, 8), ("8k", 266, 20)):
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
        m = ((rel < 10) & np.isfinite(rel)).reshape(n, -1).astype("float32")
        oy, ox = np.where(d > -1)
        ox, oy, s = ox - ox.mean(), oy - oy.mean(), m.sum(1) + 1e-6
        mx, my = (m @ ox) / s, (m @ oy) / s
        xx, yy = (m @ ox**2) / s - mx**2, (m @ oy**2) / s - my**2
        xy = (m @ (ox * oy)) / s - mx * my
        f["low_elong" + name] = np.sqrt((xx - yy) ** 2 + 4 * xy**2) / (xx + yy + 1e-6)
        f["low_offset" + name] = np.hypot(mx, my) / half
    return pd.DataFrame(f).astype("float32")


def streams(x, y):
    _, fr = dem()
    g = np.load(DIR / "drainage.npz")
    r, c = ((fr["top"] - y) // 90).astype(int), ((x - fr["left"]) // 90).astype(int)
    out = {}
    for k in g.files:
        a = g[k]
        ok = (r >= 0) & (c >= 0) & (r < a.shape[0]) & (c < a.shape[1])
        v = np.full(len(x), np.nan, "float32")
        v[ok] = a[r[ok], c[ok]]
        out["hy_" + k] = v
    return pd.DataFrame(out)


def points(x, y):
    warnings.simplefilter("ignore", RuntimeWarning)
    x, y = np.asarray(x, float), np.asarray(y, float)
    cut = np.array_split(np.arange(len(x)), max(1, len(x) // 2500))
    land = pd.concat([shape(x[i], y[i]) for i in cut], ignore_index=True)
    return pd.concat([land, streams(x, y)], axis=1)
