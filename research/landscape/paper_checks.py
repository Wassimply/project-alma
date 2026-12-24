"""Additional retrospective checks for the ALMA prospectivity working paper.

Run from the repository root with the original local Study 05 cache.
The models use the published recipes. Neither the locked file nor the old
results are updated. Only aggregate statistics go into the paper supplement.
"""
import hashlib
import json
import numpy as np
import pandas as pd
from common import CACHE, OUT
from flow import features, open_wells, predict, recipes
from verify_flow import scores


def fit():
    path = CACHE / "frozen_flow.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "0a2c5ad6a69b2642329ea0b0c1cb6d4e77d8175277f5af1692c7404e666b3ca6"
    )
    wells = pd.read_csv(path)
    frame = features()
    t = open_wells()
    assert not set(t.dec_well_number).intersection(wells.well)
    inputs = recipes(frame)
    y = np.log1p(t.yield_test_average_discharge.to_numpy())
    a, b = frame.loc[t.dec_well_number], frame.loc[wells.well]
    choices = {
        "baseline_refit": ("earlier", inputs["earlier"]),
        "full_refit": ("new", inputs["new"]),
        "matched_baseline": ("new", inputs["earlier"]),
        "no_aquifer": ("new", [c for c in inputs["new"] if c not in
                                {"d_high", "d_mid", "d_any", "d_confined"}]),
        "global_inputs": ("new", inputs["worldwide"]),
    }
    for key, (method, cols) in choices.items():
        print(key, len(cols), flush=True)
        wells[key] = predict(method, a[cols].to_numpy(), y, b[cols].to_numpy())
    wells["gpm"] = pd.read_csv(CACHE / "sealed_flow.csv").set_index(
        "dec_well_number").yield_test_average_discharge.loc[wells.well].to_numpy()
    assert wells.gpm.notna().all()
    audit = {
        "training_eligible": len(t),
        "training_pool": len(pd.read_pickle(CACHE / "train.pkl")),
        "zero_test_flows": int((wells.gpm == 0).sum()),
        "missing_first_embedding_test": int(b.sat0.isna().sum()),
        "missing_first_embedding_train": int(a.sat0.isna().sum()),
        "refit_columns": {k: len(v) for k, (_, v) in choices.items()},
        "max_abs_diff": {key: float(np.abs(wells[key] - wells[refit]).max())
                         for key, refit in [('new','full_refit'),('earlier','baseline_refit')]},
    }
    return wells, audit


def bootstrap(w, names, width=2500, draws=4000):
    """Paired spatial bootstrap on block-by-block counts of concordant pairs.

    The same weight applies to all wells in a block. Grouping the pairs first
    keeps the resampling fast. Entry zero contains the original sample.
    """
    totals = np.zeros((draws + 1, len(names) + 1))
    regions = {}
    rng = np.random.default_rng(1)
    # Match flow.compare's draw order across areas.
    groups = []
    for area, g in w.groupby("area"):
        if len(g) < 8:
            continue
        _, block = np.unique((g.x // width) * 100000 + (g.y // width), return_inverse=True)
        size = int(block.max() + 1)
        weights = np.ones((draws + 1, size))
        groups.append((area, g, block, weights))
    for k in range(1, draws + 1):
        for _, _, _, weights in groups:
            size = weights.shape[1]
            weights[k] = np.bincount(rng.integers(0, size, size), minlength=size)
    for area, g, block, weights in groups:
        size = weights.shape[1]
        i, j = np.triu_indices(len(g), 1)
        y = g.gpm.to_numpy()
        sign = np.sign(y[i] - y[j])
        bins = block[i] * size + block[j]
        def count(values):
            return np.bincount(bins, weights=values, minlength=size**2).reshape(size, size)
        valid = sign != 0
        counts = [count(valid)]
        for key in names:
            p = g[key].to_numpy()
            counts.append(count(0.5 * (sign * np.sign(p[i] - p[j]) + valid)))
        regional = np.array([((weights @ c) * weights).sum(axis=1) for c in counts]).T
        totals += regional
        base = regional[0]
        regions[area] = dict(wells=len(g), pairs=int(base[0]), blocks=size,
            ranking=dict(zip(names, (100 * base[1:] / base[0]).round(4).tolist())))
    assert totals[:, 0].min() > 0
    z = pd.DataFrame(totals[:, 1:] * 100 / totals[:, :1], columns=names)
    def interval(a):
        return [round(float(a.iloc[0]), 4), *np.percentile(a.iloc[1:], [2.5, 97.5]).round(4).tolist()]
    return dict(pairs=int(totals[0, 0]), regions=regions, ranking={n: interval(z[n]) for n in names},
                versus_baseline={n: interval(z[n] - z.earlier) for n in names if n != "earlier"},
                gain={n: interval(z.new - z[n]) for n in names if n != 'new'})


def geography(w):
    """Exploratory diagnostics only. No coordinates or individual wells exported."""
    bands = np.zeros((3, 3))
    for _, g in w.groupby("area"):
        i, j = np.triu_indices(len(g), 1)
        xy = g[["x", "y"]].to_numpy()
        dist = np.linalg.norm(xy[i] - xy[j], axis=1)
        idx = np.searchsorted([1000, 5000], dist, side="right")
        y = g.gpm.to_numpy()
        s = np.sign(y[i] - y[j])
        bands[:, 0] += np.bincount(idx, weights=s != 0, minlength=3)
        for col, name in enumerate(["earlier", "new"], 1):
            p = g[name].to_numpy()
            val = (np.sign(p[i] - p[j]) * s + (s != 0)) / 2
            bands[:, col] += np.bincount(idx, weights=val, minlength=3)
    assert bands[:, 0].sum() == 833721
    out = {"bands": [dict(pairs=int(n), earlier=round(100*a/n, 2), new=round(100*b/n, 2))
                     for n, a, b in bands]}
    # Largest test area. Rank each cell's mean well percentile among retained cells.
    g = w[w.area == "orange"]
    ranks = g[["earlier", "new", "gpm"]].rank(pct=True)
    by_cell = ranks.groupby([g.x // 2500, g.y // 2500])
    size = by_cell.size()
    selected = by_cell.mean()[size >= 10]
    order = selected.rank(method="average")
    xx, yy = [selected.index.get_level_values(i).to_numpy() for i in [0, 1]]
    out["orange_n"] = int(size[size >= 10].sum())
    out["orange_cells"] = [[int(x), int(y), *r.tolist()] for x, y, r in
                            zip(xx - xx.min(), yy.max() - yy, order.to_numpy())]
    return out


def summarize(wells, audit):
    names = ["earlier", "new", "new_no_satellite", *audit["refit_columns"]]
    result = bootstrap(wells, names)
    assert result["pairs"] == 833721
    for k, score in scores(wells, names)["ranking_pct"].items():
        assert abs(result["ranking"][k][0] - score) < 0.0006
    flow = json.loads((OUT / "flow.json").read_text())
    for n, key in zip(names[:3], ["earlier", "new", "no_satellite"]):
        p, bounds = flow['ranked_correctly'][key]
        np.testing.assert_allclose(result['ranking'][n], [p, *bounds], atol=.0501)
    result["geography"] = geography(wells)
    result["audit"] = audit
    result["five_km_gain"] = bootstrap(wells, ["earlier","new"], 5000)["gain"]["earlier"]
    result["equal_area"] = {n: round(float(np.mean([v["ranking"][n]
                             for v in result["regions"].values()])), 3) for n in names}
    result["shortlist"] = {}
    selected = {}
    for key in names[:3]:
        top = pd.concat([g.nlargest(max(1, round(len(g) / 10)), key)
                         for _, g in wells.groupby("area")])
        selected[key] = set(top.well)
        result["shortlist"][key] = dict(n=len(top), high=int((top.gpm >= 20).sum()),
                                       low=int((top.gpm < 3).sum()), median=float(top.gpm.median()))
    result["overlap"] = len(selected["earlier"] & selected["new"])
    (OUT / "paper.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    summarize(*fit())
