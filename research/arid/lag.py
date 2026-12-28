"""Inputs built from the yields of training wells in OTHER squares: what the nearest known wells gave,
overall and on the same mapped unit. A well never sees a yield from its own square, in training or in testing."""

import numpy as np
from scipy.spatial import cKDTree


def _mean(tree_xy, tree_y, q, k):
    if len(tree_xy) == 0:
        return np.full((len(q), 3), np.nan)
    k = min(k, len(tree_xy))
    d, i = cKDTree(tree_xy).query(q, k)
    d, i = d.reshape(len(q), -1), i.reshape(len(q), -1)
    wt = 1 / (d + 1000.0)
    m = (wt * tree_y[i]).sum(1) / wt.sum(1)
    return np.c_[m, np.log1p(d[:, 0]), np.log1p(d[:, -1])]


def lag(txy, ty, tsq, tunit, qxy, qsq, qunit, k=10):
    """For each query well: weighted mean outcome of the k nearest training wells outside its own square,
    distance to the nearest and to the k-th; then the same among training wells on the same map unit."""
    out = np.full((len(qxy), 6), np.nan)
    for s in np.unique(qsq):
        q = np.where(qsq == s)[0]
        other = tsq != s
        out[q, :3] = _mean(txy[other], ty[other], qxy[q], k)
        for u in np.unique(qunit[q]):
            qu = q[qunit[q] == u]
            same = other & (tunit == u)
            if same.sum() >= 3:
                out[qu, 3:] = _mean(txy[same], ty[same], qxy[qu], min(k, 5))
    return out
