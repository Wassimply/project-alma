"""Rank well flow from the landscape.

python flow.py develop    whole 20 km areas left out of training, known wells only
python flow.py freeze     train on every open well and lock predictions for the sealed ones
python flow.py score      open the sealed flows and score once
"""

import hashlib
import json
import sys
import warnings

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from scipy.spatial import cKDTree
from sklearn.ensemble import ExtraTreesRegressor

from common import CACHE, OLD, OUT
from landscape import points, satellite
from stations import fresh
from wells import opened, positions

warnings.simplefilter("ignore")


def features():
    path = CACHE / "features.pkl"
    if not path.exists():
        w = positions()
        f = points(w.x, w.y)
        e = satellite(w.longitude.to_numpy(), w.latitude.to_numpy())
        f = pd.concat(
            [w[["x", "y"]], f, pd.DataFrame(e, columns=[f"sat{i}" for i in range(128)])],
            axis=1,
        )
        f.index = w.dec_well_number
        f.to_pickle(path)
    return pd.read_pickle(path)


def recipes(f):
    sat = [c for c in f if c.startswith("sat")]
    local = [c for c in f if c.startswith(("surf_", "share_", "bed", "d_"))]
    return {
        "earlier": ["x", "y"] + [c for c in f if c.startswith("surf_")],
        "worldwide": [c for c in f if c not in ["x", "y"] + local],
        "no_satellite": [c for c in f if c not in sat],
        "new": list(f),
    }


def boosted(**k):
    p = dict(subsample_freq=1, reg_lambda=5, n_jobs=-1, verbose=-1, random_state=0)
    return LGBMRegressor(**(p | dict(subsample=0.7) | k))


def z(v):
    return (v - v.mean()) / v.std()


def predict(name, a, y, b):
    if name == "earlier":
        m = LGBMRegressor(
            n_estimators=150,
            learning_rate=0.05,
            num_leaves=16,
            min_child_samples=200,
            verbose=-1,
        )
        return m.fit(a, y).predict(b)
    m = boosted(
        n_estimators=1200,
        learning_rate=0.025,
        num_leaves=63,
        min_child_samples=60,
        colsample_bytree=0.2,
    )
    e = ExtraTreesRegressor(
        300, min_samples_leaf=5, max_features=0.2, n_jobs=-1, random_state=0
    )
    a0, b0 = np.nan_to_num(a), np.nan_to_num(b)
    return z(m.fit(a, y).predict(b)) + z(e.fit(a0, y).predict(b0))


def squares(xy, size, seed):
    o = np.random.default_rng(seed).uniform(0, size, 2)
    g = ((xy + o) // size).astype(int)
    return g[:, 0] * 100000 + g[:, 1]


def ranked(y, p, g, cap=60, seed=0):
    """Share of well pairs in the same area put in the right order. Guessing gives 50%."""
    r, good, total = np.random.default_rng(seed), 0, 0
    for b in np.unique(g):
        i = np.where(g == b)[0]
        if len(i) < 8:
            continue
        i = r.choice(i, cap, False) if len(i) > cap else i
        a, c = np.triu_indices(len(i), 1)
        a, c = i[a], i[c]
        k = y[a] != y[c]
        s = np.sign(y[a] - y[c]) * np.sign(p[a] - p[c])
        good, total = good + ((s[k] + 1) / 2).sum(), total + k.sum()
    return good / total


def open_wells():
    t = pd.read_pickle(CACHE / "train.pkl")
    return t[t.yield_test_average_discharge.between(0, 5000)].reset_index(drop=True)


def develop():
    t, f = open_wells(), features()
    y, xy = np.log1p(t.yield_test_average_discharge.to_numpy()), t[["x", "y"]].to_numpy()
    area = squares(xy, 20000, 0)
    names = np.unique(area)
    fold = np.random.default_rng(0).integers(0, 5, len(names))
    fold = fold[np.searchsorted(names, area)]
    out = {}
    for name, cols in recipes(f).items():
        x, p = f.loc[t.dec_well_number, cols].to_numpy(), np.zeros(len(y))
        for j in range(5):
            b, a = np.where(fold == j)[0], np.where(fold != j)[0]
            a = a[cKDTree(xy[b]).query(xy[a])[0] > 1250]
            p[b] = predict(name, x[a], y[a], x[b])
        out[name] = round(100 * ranked(y, p, area), 2)
        print(name, out[name], flush=True)
    (OUT / "development_flow.json").write_text(json.dumps(out, indent=2) + "\n")


def freeze():
    path = CACHE / "frozen_flow.csv"
    assert not path.exists(), "already frozen"
    t, f = open_wells(), features()
    ids = pd.read_csv(CACHE / "sealed_ids.csv").dec_well_number
    assert not set(ids) & set(t.dec_well_number)
    y = np.log1p(t.yield_test_average_discharge.to_numpy())
    o = f.loc[ids, ["x", "y"]].reset_index(names="well")
    for name, cols in recipes(f).items():
        x = f[cols]
        a, b = x.loc[t.dec_well_number].to_numpy(), x.loc[ids].to_numpy()
        o[name] = predict(name, a, y, b)
    s = fresh()
    d, i = cKDTree(s[["x", "y"]]).query(o[["x", "y"]])
    o["area"], o["station_m"] = s.survey.to_numpy()[i], d
    o.to_csv(path, index=False)
    print(hashlib.sha256(path.read_bytes()).hexdigest())


def compare(o, names, draws):
    """Pairs ranked correctly inside each area, with ranges from resampled 2.5 km squares."""
    y, area = o.gpm.to_numpy(), o.area.to_numpy()
    square = (o.x // 2500 * 100000 + o.y // 2500).to_numpy()
    m = {}
    for a in np.unique(area):
        i = np.where(area == a)[0]
        if len(i) < 8:
            continue
        s = np.sign(y[i][:, None] - y[i][None])
        v = (s != 0).astype("float32")
        c = {}
        for n in names:
            p = o[n].to_numpy()[i]
            c[n] = v * (1 + s * np.sign(p[:, None] - p[None])) / 2
        m[a] = i, v, c

    def total(w):
        good, every, each = dict.fromkeys(names, 0.0), 0.0, {}
        for a, (i, v, c) in m.items():
            k = w[i]
            d = k @ v @ k
            each[a] = {n: round(float(100 * (k @ c[n] @ k) / d), 1) for n in names} if d else {}
            every += d
            for n in names:
                good[n] += k @ c[n] @ k
        return {n: 100 * good[n] / every for n in names}, each

    point, each = total(np.ones(len(o)))
    rng, rows = np.random.default_rng(1), []
    for _ in range(draws):  # neighbouring wells are alike, so whole squares are drawn
        w = np.zeros(len(o))
        for i, _, _ in m.values():
            u, where = np.unique(square[i], return_inverse=True)
            w[i] = np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u))[where]
        rows.append(total(w)[0])
    return point, pd.DataFrame(rows), each, {a: v[0] for a, v in m.items()}


def span(s):
    return [round(float(v), 1) for v in np.percentile(s, [2.5, 97.5])]


def held_before():
    """Wells whose flow the earlier ALMA studies had already downloaded."""
    names = ["south-training", "north-training", "heldout"]
    paths = [OLD / f"duration/{n}.csv" for n in names] + [OLD / "raw/oneonta-wells.csv"]
    return set(pd.concat([pd.read_csv(p, dtype=str) for p in paths]).dec_well_number)


def checks(o, draws=2000):
    """Does the gain survive on never-held wells, and without any single survey area?"""

    def gain(k):
        point, b, _, _ = compare(o[k].reset_index(drop=True), ["earlier", "new"], draws)
        return {
            "wells": int(k.sum()),
            "earlier": round(point["earlier"], 1),
            "new": round(point["new"], 1),
            "gain": [round(point["new"] - point["earlier"], 1), span(b.new - b.earlier)],
        }

    out = {"flows_never_held_by_alma": gain(~o.well.isin(held_before()))}
    return out | {f"without_{a}": gain(o.area != a) for a in sorted(o.area.unique())}


def score(draws=4000):
    o = pd.read_csv(CACHE / "frozen_flow.csv")
    o = o.rename(columns={"new_no_satellite": "no_satellite"})  # name used when it was locked
    o["gpm"] = opened().loc[o.well].to_numpy()
    names = [n for n in ("earlier", "worldwide", "no_satellite", "new") if n in o]
    y, area = o.gpm.to_numpy(), o.area.to_numpy()
    point, b, each, inside = compare(o, names, draws)

    def group(k):
        return {
            "wells": int(k.sum()),
            "at_least_20_gpm": round(float((y[k] >= 20).mean()), 3),
            "under_3_gpm": round(float((y[k] < 3).mean()), 3),
            "median_gpm": float(np.median(y[k])),
        }

    out = {
        "sealed_wells": len(o),
        "ranked_correctly": {n: [round(point[n], 1), span(b[n])] for n in names},
        "gain_over_earlier": {
            n: [round(point[n] - point["earlier"], 1), span(b[n] - b.earlier)]
            for n in names[1:]
        },
        "satellite_adds": [
            round(point["new"] - point["no_satellite"], 1),
            span(b.new - b.no_satellite),
        ],
        "by_area": {a: {"wells": len(i), **each[a]} for a, i in inside.items()},
        "all_wells": group(np.isin(area, list(inside))),
        "best_ranked_tenth": {},
        "checks": checks(o),
    }
    for n in names:
        k = np.zeros(len(o), bool)
        for i in inside.values():
            order = i[np.argsort(-o[n].to_numpy()[i], kind="stable")]
            k[order[: max(1, round(0.1 * len(i)))]] = True
        out["best_ranked_tenth"][n] = group(k)
    (OUT / "flow.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    {"develop": develop, "freeze": freeze, "score": score}[sys.argv[1]]()
