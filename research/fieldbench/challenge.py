"""Post-hoc challenge: can an uncomplicated electrical rule match the trained model?"""

import io
import json
import zipfile

import numpy as np
import pandas as pd
from benchmark import comparison, estimate, summary
from fetch import CACHE, OUT


def rock_test(d, y):
    """Remove a whole geology class and repetitions of any test coordinate token or predictor pair."""
    xy = list(zip(d.east, d.north))
    feats = list(zip(d.power, d.magnitude))
    p = np.empty(len(d))
    n = []
    for rock in sorted(d.geol.unique()):
        te = (d.geol == rock).to_numpy()
        blocked = {v for keep, v in zip(te, xy) if keep}
        profiles = {v for keep, v in zip(te, feats) if keep}
        tr = ~te & np.array([a not in blocked and b not in profiles for a, b in zip(xy, feats)])
        assert not set(d.geol[te]) & set(d.geol[tr])
        p[te] = estimate(np.asarray(feats)[tr], np.asarray(feats)[te], y[tr])
        n.append({"held_out": rock, "train": int(tr.sum()), "test": int(te.sum())})
    return p, n


def bag():
    with zipfile.ZipFile(CACHE / "bagoue.zip") as z:
        d = pd.read_csv(io.BytesIO(next(z.read(x) for x in z.namelist() if x.endswith(".csv"))))
    stats = {}
    for tag, limit in [("positive", 0), ("above_one", 1)]:
        orig = pd.read_csv(OUT / f"bagoue_{tag}.csv")
        y = (d.flow > limit).to_numpy(dtype=float)
        p, n = rock_test(d, y)
        # Product favours anomalies both wide and high in magnitude. No yield training.
        x = {
            "width": d.power.values,
            "magnitude": d.magnitude.values,
            "product": (d.power * d.magnitude).values,
            "held_rock": p,
        }
        for split, g in [("groups", orig.area.values), ("lithology", d.geol.values)]:
            scores = dict(x)
            if split == "groups":
                scores["grouped_learner"] = orig.width_magnitude_score.values
            estimates = {name: np.c_[a, np.full(len(y), np.nan)] for name, a in scores.items()}
            table, raw = summary(
                y,
                d.flow.to_numpy(),
                estimates,
                g,
                orig.fold.values if split == "groups" else pd.factorize(g)[0],
                "product",
                ["width", "magnitude", "product"],
            )
            table["holdouts"] = n
            stats[f"{tag}_{split}"] = table
            if split == "lithology":
                raw.to_csv(OUT / f"held_rock_{tag}.csv", index=False, float_format="%.12g")
    return stats


def quality():
    # Added comparison against the strongest simple Maysan development comparator
    # after seeing scores. All candidates have the same 2 km training buffer.
    d = pd.read_csv(OUT / "maysan.csv")
    d = d[d.eligible]
    g = d.area.to_numpy()
    y = d.outcome.to_numpy()
    return {
        k: comparison(y, d[k + "_pick"].to_numpy(), d.depth_pick.to_numpy(), g)
        for k in ["position", "terrain_depth", "map_satellite", "map_satellite_depth", "nearby_5"]
    }


if __name__ == "__main__":
    (OUT / "challenge.json").write_text(
        json.dumps({"electrical": bag(), "salinity": quality()}, indent=2, allow_nan=False) + "\n"
    )
