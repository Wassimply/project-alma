"""Wider terrain context from the same elevation model, on a 300 m grid: relief, position and regional slope
within 10, 25 and 50 km, and how close higher ground is. Worldwide input (Copernicus GLO-30 only)."""

import json

import numpy as np
import pandas as pd
from scipy import ndimage as nd

from common import CACHE

DIR = CACHE / "dem"


def grid():
    path = DIR / "dem300.npy"
    if not path.exists():
        z = np.load(DIR / "dem30.npy", mmap_mode="r")
        h, w = z.shape[0] // 10, z.shape[1] // 10
        d = np.empty((h, w), "float32")
        for i in range(0, h, 400):
            a = np.array(z[i * 10 : min(h, i + 400) * 10, : w * 10])
            d[i : i + 400] = np.nanmean(a.reshape(-1, 10, w, 10), (1, 3))
        np.save(path, d)
    return np.load(path)


def layers():
    path = DIR / "wide.npz"
    if path.exists():
        return np.load(path)
    z = grid()
    land = np.isfinite(z)
    z = np.where(land, z, 0).astype("float32")
    out = {}
    for km in (10, 25, 50):
        n = int(2 * km * 1000 / 300) | 1
        mean = nd.uniform_filter(z, n, mode="nearest")
        sq = nd.uniform_filter(z * z, n, mode="nearest")
        out[f"w_tpi{km}"] = z - mean
        out[f"w_sd{km}"] = np.sqrt(np.maximum(sq - mean * mean, 0))
        small = z[::4, ::4]
        m = max(3, (n // 4) | 1)
        hi = nd.maximum_filter(small, m, mode="nearest")
        lo = nd.minimum_filter(small, m, mode="nearest")
        up = np.repeat(np.repeat(hi, 4, 0), 4, 1)[: z.shape[0], : z.shape[1]]
        dn = np.repeat(np.repeat(lo, 4, 0), 4, 1)[: z.shape[0], : z.shape[1]]
        pad = ((0, z.shape[0] - up.shape[0]), (0, z.shape[1] - up.shape[1]))
        up, dn = np.pad(up, pad, mode="edge"), np.pad(dn, pad, mode="edge")
        out[f"w_below_max{km}"] = up - z
        out[f"w_above_min{km}"] = z - dn
        gy, gx = np.gradient(mean, 300)
        out[f"w_slope{km}"] = np.hypot(gx, gy) * 1000  # metres per km
        out[f"w_dir_s{km}"], out[f"w_dir_c{km}"] = np.sin(np.arctan2(gx, gy)), np.cos(np.arctan2(gx, gy))
    smooth = nd.uniform_filter(z, 17, mode="nearest")  # 5 km mean
    for rise in (100, 300):
        # distance to ground that stands at least `rise` metres above this cell's 5 km surroundings
        best = np.full(z.shape, 200000.0, "float32")
        for level in range(0, 1400, 50):
            d = nd.distance_transform_edt(~(smooth >= level + rise)) * 300
            k = (smooth >= level) & (smooth < level + 50)
            best[k] = np.minimum(d[k], 200000)
        out[f"w_upland{rise}_m"] = best
    out["w_coast_m"] = (nd.distance_transform_edt(z > 0.5) * 300).astype("float32")
    np.savez(path, **{k: v.astype("float32") for k, v in out.items()})
    return np.load(path)


def sample(x, y):
    fr = json.loads((DIR / "frame.json").read_text())
    g = layers()
    r, c = ((fr["top"] - y) // 300).astype(int), ((x - fr["left"]) // 300).astype(int)
    f = {}
    for k in g.files:
        a = g[k]
        v = a[np.clip(r, 0, a.shape[0] - 1), np.clip(c, 0, a.shape[1] - 1)]
        f[k] = np.log1p(v) if k.endswith("_m") else v
    return pd.DataFrame(f).astype("float32")
