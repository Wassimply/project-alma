"""Explicitly exploratory checks prompted by initial results. Do not use as confirmation."""

import io
import json
import re
import zipfile

import numpy as np
import pandas as pd
from benchmark import auc, fit, summary
from fetch import CACHE, OUT
from pypdf import PdfReader
from surveys import masked_groups


def reduced():
    with zipfile.ZipFile(CACHE / "bagoue.zip") as z:
        d = pd.read_csv(io.BytesIO(next(z.read(x) for x in z.namelist() if x.endswith(".csv"))))
    prev = pd.read_csv(OUT / "bagoue.csv")
    groups, _ = masked_groups(d)
    assert np.array_equal(pd.factorize(groups, sort=True)[0], prev.area)
    flow = d.flow.to_numpy()
    geol = pd.get_dummies(d.geol, dtype=float).values
    basic = d[["power", "magnitude"]].values
    basic4 = pd.get_dummies(d[["power", "magnitude", "type", "shape"]], dtype=float).values
    methods = {
        "rock_class": geol,
        "width_magnitude": basic,
        "basic_four": basic4,
        "no_fracture_index": np.c_[basic4, d.ohmS],
        "no_derived_indices": np.c_[basic4, geol],
        "all_six": np.c_[basic4, d.ohmS, d.sfi],
    }
    stats = {}
    for key, limit in [("positive", 0), ("above_one", 1)]:
        y = (flow > limit).astype(float)
        preds, fold, _checks = fit(groups, None, 0, y, flow, methods)
        assert np.array_equal(fold, prev.fold)
        stats[key], raw = summary(y, flow, preds, groups, fold, "rock_class")
        raw.to_csv(OUT / f"bagoue_{key}.csv", index=False, float_format="%.12g")
    stats["sfi"] = {
        "zero_by_flow": pd.crosstab(
            d.sfi.fillna(-1).map(lambda x: "missing" if x < 0 else ("zero" if x == 0 else "positive")),
            d.flow.gt(0),
        ).to_dict(),
        "nonpositive_ohms_or_missing_dry": int((d.ohmS.fillna(0).le(0) & d.flow.eq(0)).sum()),
    }
    return stats


def tie_checks(frame):
    """Expected successes under uniformly breaking ties and conditional AUC per area."""
    d = frame.loc[frame.eligible].copy()
    results = {}
    for col in d.filter(regex=r"_score$").columns:
        exp = 0.0
        boundary = 0
        av = []
        for _, a in d.groupby("area"):
            k = (len(a) + 3) // 4
            cut = np.sort(a[col].values)[-k]
            above = a[col] > cut
            tied = a[col] == cut
            n = k - above.sum()
            exp += a.outcome[above].sum() + n * a.outcome[tied].mean()
            boundary += int(n < tied.sum())
            rank = auc(a.outcome.to_numpy(), a[col].to_numpy())
            if rank is not None:
                av.append(rank)
        results[col[:-6]] = {
            "tie_mean": float(exp),
            "tied_areas": boundary,
            "within_area_auc": float(np.mean(av)) if av else None,
            "mixed_areas": len(av),
        }
    results["uniform_expected"] = float(
        sum(a.outcome.mean() * ((len(a) + 3) // 4) for _, a in d.groupby("area"))
    )
    return results


def kenya():
    """JICA tables AD6.2.2 and AD6.3.1. Keep repeat attempts, omit uncertain links."""
    pages = PdfReader(CACHE / "turkana.pdf").pages
    plans = pages[165].extract_text()
    drilling = pages[168].extract_text()
    text = pages[167].extract_text()
    assert "7 boreholes out of 27" in text
    lines = [line for line in drilling.splitlines() if re.match(r"^\d+ ", line)]
    assert len(lines) == 27 and drilling.splitlines().count("dry") == 7
    records = []
    for i, line in enumerate(lines, start=1):
        # Dates and depth separate name from aquifer, water-strike, rest level and yield.
        m = re.match(r"^(\d+)\s+(.*?)\s+\d+/\d+\s+\d+/\d+\s+(\d+)\s+(.*)$", line)
        assert m and int(m[1]) == i
        name = re.sub("^East +", "", m[2]).strip()
        status = m[4].startswith("(")
        v = m[4].split()
        yield_obs = None if status or v[3] == "N/A" else float(v[3])
        tag = re.sub(r" (?:\([13]\)|[13])$", "", name)
        # Exact unique place names only. No substitution from coordinates representing a large area.
        possible = [
            x for x in plans.splitlines() if re.match(r"^\d+ [A-Z]\d-\d " + re.escape(tag) + " ", x)
        ]
        match = len(possible) == 1 and tag == name
        records.append(
            {
                "attempt": i,
                "site_group": tag,
                "depth": int(m[3]),
                "dry": status,
                "tested_flow": yield_obs,
                "possible_unique_plan": match,
            }
        )
    d = pd.DataFrame(records)
    assert d.dry.sum() == 7
    assert (d.loc[~d.dry, "tested_flow"].dropna() > 0).all()
    # Save only derived counts and numeric results, never copied report pages or named locations.
    return {
        "attempts": len(d),
        "dry": int(d.dry.sum()),
        "water": int((~d.dry).sum()),
        "named_sites": d.site_group.nunique(),
        "flow_tests": int(d.tested_flow.notna().sum()),
        "exact_name_candidates": int(d.possible_unique_plan.sum()),
        "verified_sensor_matches": 0,
        "min_drilled_m": int(d.depth.min()),
        "max_drilled_m": int(d.depth.max()),
    }


def main():
    out = {"kenya": kenya(), "ablation": reduced(), "ties": {}}
    for f in [
        "bagoue",
        "bagoue_positive",
        "bagoue_above_one",
        "maysan",
        "maysan_unflagged",
        "california_em",
        "california",
        "transfer",
        "australia",
    ]:
        if (OUT / (f + ".csv")).exists():
            out["ties"][f] = tie_checks(pd.read_csv(OUT / (f + ".csv")))
    (OUT / "sensitivity.json").write_text(
        json.dumps(out, indent=2, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


if __name__ == "__main__":
    main()
