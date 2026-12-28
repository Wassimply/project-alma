"""Scores and learners shared by development and the sealed test."""

import warnings

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import rankdata

import common  # noqa: F401  (adds the lightgbm folder to the path)
from lightgbm import LGBMRegressor
from sklearn.ensemble import ExtraTreesRegressor

warnings.simplefilter("ignore")


def concordance(y, p):
    """Share of pairs with different outcomes put in the right order; prediction ties count half."""
    n = len(y)
    if n < 2:
        return np.nan, 0
    o = np.lexsort((p, y))
    y, p = y[o], p[o]
    # count pairs (i<j in y order, y differs) with p[i]<p[j], ties half: use ranks and a merge count
    r = rankdata(p)  # average ranks, so ties give half credit through the sum below
    # For each distinct outcome level, compare its predictions with all lower levels.
    good, total = 0.0, 0.0
    order = np.argsort(p, kind="stable")
    ps = p[order]
    levels, start = np.unique(y, return_index=True)
    if len(levels) < 2:
        return np.nan, 0
    end = np.r_[start[1:], n]
    lower_sorted = np.empty(0)
    for a, b in zip(start, end):
        cur = p[a:b]
        if len(lower_sorted):
            lo = np.searchsorted(lower_sorted, cur, "left")
            hi = np.searchsorted(lower_sorted, cur, "right")
            good += lo.sum() + 0.5 * (hi - lo).sum()
            total += len(cur) * len(lower_sorted)
        lower_sorted = np.sort(np.r_[lower_sorted, cur])
    return good / total, total


def inside(y, p, square, least=10):
    """Main score: pairs ranked correctly inside each 50 km square, squares weighted by their wells."""
    rows = []
    for s in pd.unique(square):
        i = np.where(square == s)[0]
        if len(i) < least:
            continue
        c, pairs = concordance(y[i], p[i])
        if pairs:
            rows.append((s, len(i), c))
    t = pd.DataFrame(rows, columns=["square", "wells", "score"])
    return 100 * float((t.wells * t.score).sum() / t.wells.sum()), t


def overall(y, p):
    return 100 * concordance(y, p)[0]


def z(v):
    return (v - v.mean()) / (v.std() + 1e-9)


def boosted(**k):
    p = dict(subsample_freq=1, reg_lambda=5, n_jobs=-1, verbose=-1, random_state=0)
    return LGBMRegressor(**(p | dict(subsample=0.7) | k))


def gentle(a, y, b):
    """The earlier recipe's learner."""
    m = LGBMRegressor(n_estimators=150, learning_rate=0.05, num_leaves=16, min_child_samples=200, verbose=-1)
    return m.fit(a, y).predict(b)


def study05(a, y, b):
    """The Study 05 learner, unchanged: 1,200 boosted trees plus 300 extra trees, standardised and averaged."""
    m = boosted(n_estimators=1200, learning_rate=0.025, num_leaves=63, min_child_samples=60, colsample_bytree=0.2)
    e = ExtraTreesRegressor(300, min_samples_leaf=5, max_features=0.2, n_jobs=-1, random_state=0)
    a0, b0 = np.nan_to_num(a), np.nan_to_num(b)
    return z(m.fit(a, y).predict(b)) + z(e.fit(a0, y).predict(b0))


def folds(square, k=5, seed=0):
    names = np.unique(square)
    f = np.random.default_rng(seed).permutation(len(names)) % k
    return f[np.searchsorted(names, square)]


def crossfit(fit, x, y, xy, fold, gap=1250.0):
    """Predict every development well from squares it is not in, dropping training wells within the gap."""
    p = np.full(len(y), np.nan)
    for j in np.unique(fold):
        b, a = np.where(fold == j)[0], np.where(fold != j)[0]
        a = a[cKDTree(xy[b]).query(xy[a])[0] > gap]
        p[b] = fit(x[a], y[a], x[b])
    return p


def bootstrap(table_by_method, draws=4000, seed=1):
    """Resample whole squares. table_by_method: {name: DataFrame(square, wells, score)} on the same squares."""
    names = list(table_by_method)
    base = table_by_method[names[0]]
    w = base.wells.to_numpy(float)
    s = np.column_stack([table_by_method[n].score.to_numpy() for n in names])
    rng = np.random.default_rng(seed)
    k = rng.integers(0, len(w), (draws, len(w)))
    out = 100 * (w[k][:, :, None] * s[k]).sum(1) / w[k].sum(1)[:, None]
    return pd.DataFrame(out, columns=names)
