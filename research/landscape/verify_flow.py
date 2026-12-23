"""Check published point estimates from the saved predictions. No network or model calls."""

import hashlib
import json

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from common import CACHE, OLD


def scores(o, names):
    hits = np.zeros(len(names))
    pairs = 0
    top = []
    for _, rows in o.groupby("area"):
        if len(rows) < 8:
            continue
        i, j = np.triu_indices(len(rows), 1)
        y = rows.gpm.to_numpy()
        sign = np.sign(y[i] - y[j])
        pairs += int((sign != 0).sum())
        z = rows[names].to_numpy()
        hits += ((np.sign(z[i] - z[j]) * sign[:, None] + (sign != 0)[:, None]) / 2).sum(
            axis=0
        )
        top.extend(rows.nlargest(max(1, round(0.1 * len(rows))), "new").gpm)
    return {
        "wells": len(o),
        "pairs": pairs,
        "ranking_pct": dict(zip(names, (100 * hits / pairs).round(3).tolist())),
        "selected": len(top),
        "selected_20_gpm": int((np.asarray(top) >= 20).sum()),
        "all_20_gpm": int((o.gpm >= 20).sum()),
    }


def main():
    flow = CACHE / "frozen_flow.csv"
    assert (
        hashlib.sha256(flow.read_bytes()).hexdigest()
        == "0a2c5ad6a69b2642329ea0b0c1cb6d4e77d8175277f5af1692c7404e666b3ca6"
    )
    o = pd.read_csv(flow)
    t = pd.read_pickle(CACHE / "train.pkl")
    assert o.well.is_unique and not set(t.dec_well_number) & set(o.well)
    o["gpm"] = (
        pd.read_csv(CACHE / "sealed_flow.csv")
        .set_index("dec_well_number")
        .yield_test_average_discharge.loc[o.well]
        .to_numpy()
    )
    assert o.gpm.notna().all()
    cols = ["x", "y"]
    d, idx = cKDTree(t[cols]).query(o[cols], k=5)
    assert d.min() > 1250
    o["train_five"] = t.yield_test_average_discharge.to_numpy()[idx].mean(axis=1)
    o["train_five_log"] = np.log1p(t.yield_test_average_discharge.to_numpy()[idx]).mean(
        axis=1
    )
    # Diagnostic only. Other test outcomes are available in these scenarios.
    for group, pool in [
        ("test", o),
        (
            "all",
            pd.concat([o, t.rename(columns={"yield_test_average_discharge": "gpm"})]),
        ),
    ]:
        indices = cKDTree(pool[cols]).query(o[cols], k=6)[1]
        ix = np.array([row[row != i][:5] for i, row in enumerate(indices)])
        a = pool.gpm.to_numpy()[ix]
        o[group + "_five"] = a.mean(axis=1)
        o[group + "_five_log"] = np.log1p(a).mean(axis=1)
    files = [
        "duration/south-training.csv",
        "duration/north-training.csv",
        "duration/heldout.csv",
        "raw/oneonta-wells.csv",
    ]
    held = set(
        pd.concat([pd.read_csv(OLD / f, dtype=str) for f in files]).dec_well_number
    )
    result = {
        "training": len(t),
        "full": scores(
            o,
            [
                "earlier",
                "new",
                "train_five",
                "train_five_log",
                "test_five",
                "all_five",
                "test_five_log",
                "all_five_log",
            ],
        ),
        "subset": scores(o[~o.well.isin(held)], ["earlier", "new", "train_five"]),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
