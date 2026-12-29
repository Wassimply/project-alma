"""Sensor checks only. These outcomes are never passed to the discovery fit."""

import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from benchmark import SEED
from fetch import CACHE, OUT
from instruments import caldata, centered, named, raw, sections
from pairs import pair_card, pairs
from scipy.io import loadmat
from scipy.ndimage import gaussian_filter1d
from scipy.stats import spearmanr
from surveys import reader


def hv_curve(s, hz):
    # Detrend per 20 s window and exclude the loudest 15%. Use a common log grid.
    size = hz * 20
    k = (len(s) // size) * size
    w = centered(s, k).reshape(-1, size, 3).copy()
    w -= w.mean(axis=1, keepdims=True)
    energy = np.sqrt(np.mean(w**2, axis=(1, 2)))
    w = w[energy <= np.quantile(energy, 0.85)]
    ft = np.abs(np.fft.rfft(w * np.hanning(size)[None, :, None], axis=1))
    fr = np.fft.rfftfreq(size, 1 / hz)
    f = np.geomspace(1, 40, 240)
    powers = np.array([[np.interp(f, fr, ch) for ch in win.T] for win in ft])
    sm = gaussian_filter1d(powers, 3, axis=-1)
    ratio = np.sqrt(np.mean(sm[:, 1:] ** 2, axis=1)) / np.maximum(sm[:, 0], 1e-12)
    curve = np.median(np.log(np.maximum(1e-12, ratio)), axis=0)
    return f, curve


def peak(s, hz):
    f, h = hv_curve(s, hz)
    return f[h.argmax()]


def mismatch(ref, model, groups):
    # Derangement by rotating randomly ordered values within each profile.
    rng = np.random.default_rng(SEED)
    table = np.tile(np.arange(len(ref)), (2000, 1))
    for g in np.unique(groups):
        idx = np.flatnonzero(groups == g)
        order = np.array([rng.permutation(idx) for _ in range(len(table))])
        table[np.arange(len(table))[:, None], order] = np.roll(order, 1, axis=1)
    assert (table != np.arange(len(ref))).all()
    err = np.median(np.abs(np.log2(model[table] / ref)), axis=1)
    score = np.median(np.abs(np.log2(model / ref)))
    return {
        "median_abs_octaves": float(score),
        "median_shuffled": float(np.median(err)),
        "within_20pct": int(np.sum(np.abs(model / ref - 1) <= 0.2)),
        "shuffle_fraction": float((1 + (err <= score).sum()) / (1 + len(err))),
    }


def madagascar(dest=OUT):
    rows = []
    preds = reader("audio", dest) / 10
    seen = set()
    with zipfile.ZipFile(CACHE / "madagascar.zip") as z:
        table = pd.read_csv(io.BytesIO(named(z, "criteria_report.csv")), index_col=0).T
        table.index = table.index.str.split("conv").str[0]
        xyz = pd.read_csv(io.BytesIO(named(z, "surveynames.csv"))).set_index("TEM")
        model = loadmat(io.BytesIO(named(z, ".mat")), variable_names=["model_end"])["model_end"].T
        assert model.shape == (37, 68) and np.all(model[:, 0] == 15)
        assert len(set(map(tuple, model[:, 1:3]))) == len(model)
        for key in sorted(z.namelist()):
            if "/2-Raw_HVSR_Data/" not in key or not key.endswith(".SAF"):
                continue
            site = Path(key).stem
            s, hz, meta = raw(z, key)
            h = hashlib.sha256(s.tobytes()).hexdigest()
            if h in seen:
                raise ValueError("Duplicate seismic samples")
            seen.add(h)
            # Repeated extrema flag possible clipping, without assuming instrument full scale.
            counts = np.maximum((s == s.max(axis=0)).sum(0), (s == s.min(axis=0)).sum(0))
            ref = table.loc[site]
            rec = {
                "station": site,
                "line": site[:2],
                "date": meta["START_TIME"].split()[:3],
                "hz": hz,
                "samples": len(s),
                "max_extreme_repeats": int(counts.max()),
                "processed_hz": ref.f0,
                "audio_hz": float(preds[site]),
                "instrument": meta["SENSOR_NAME"],
            }
            for seconds in [250, 600, 1200]:
                w = centered(s, seconds * hz)
                rec[f"peak_{seconds}"] = peak(w, hz)
                # Compare separate halves of each window budget to avoid overlapping replicates.
                a, b = np.split(w, 2)
                rec[f"drift_{seconds}"] = np.median(np.abs(hv_curve(a, hz)[1] - hv_curve(b, hz)[1]))
            here = ref[["East", "North"]].to_numpy(float)
            hits = np.flatnonzero((model[:, 1:3] == here).all(1))
            rec["exact_position"] = bool(len(hits) == 1)
            rec["exact_name"] = site in xyz.index and np.array_equal(here, xyz.loc[site].iloc[3:5].values)
            if rec["exact_position"] and rec["exact_name"]:
                m = model[hits[0]]
                d = np.cumsum(m[37:52])
                weights = (np.minimum(d, 40) - np.maximum(np.r_[0, d[:-1]], 10)).clip(0)
                assert np.isclose(weights.sum(), 30) and (m[52:67] > 0).all()
                rec["resistivity_10_40"] = np.exp(np.average(np.log(m[52:67]), weights=weights))
            rows.append(rec)
    df = pd.DataFrame(rows)
    df["date"] = df.date.apply(lambda v: "-".join(v))
    df.to_csv(dest / "madagascar.csv", index=False, float_format="%.9g")
    assert len(df) == 38
    results = {
        "raw": len(df),
        "points": len(xyz),
        "em_models": len(model),
        "matches_xy": int(df.exact_position.sum()),
        "strict_matches": int(df.resistivity_10_40.count()),
        "max_extreme_repeats": int(df.max_extreme_repeats.max()),
        "days": sorted(df.date.unique()),
        "instruments": sorted(df.instrument.unique()),
        "audio_unique": int(df.audio_hz.nunique()),
        "structural_correlation": float(
            spearmanr(df.peak_1200, df.resistivity_10_40, nan_policy="omit").statistic
        ),
        "drift": {str(t): float(df[f"drift_{t}"].median()) for t in [250, 600, 1200]},
        "fewer_differences": int((df.drift_1200 < df.drift_250).sum()),
    }
    for col in ["peak_250", "peak_600", "peak_1200", "audio_hz"]:
        results[col] = mismatch(df.processed_hz.values, df[col].values, df.line.values)
    return results


def pair_checks(dest=OUT):
    data = json.loads((dest / "pairs.json").read_text())
    w = caldata()
    links = sections(w)
    w = w.iloc[[a[0] for a in links]]
    table = pd.read_csv(dest / "california_em.csv")
    truth = w.TDS_mg_L.values
    order = list(pairs(w))
    matrices = [m[-1] for m in links]
    rec = []
    for i, (a, b) in enumerate(order + [(b, a) for a, b in order]):
        entry = data["rows"][i]
        q, r = matrices[a], matrices[b]
        assert hashlib.sha256(pair_card(q, r)).hexdigest() == entry["image"]
        choice = entry["choice"]
        checks = [
            entry[j] is not None and np.isclose(float(f"{10 ** (v / 10 - 1):.2g}"), entry[j])
            for j, v in [("upper", q[2, 3]), ("lower", r[2, 3])]
        ]
        row = {
            "pair": i % len(order),
            "reversed": i >= len(order),
            "valid": choice in ("A", "B"),
            "chose_A": choice == "A",
            "read_cells": int(sum(checks)),
            "tie": truth[a] == truth[b],
            "both_read": bool(all(checks)),
            "same_fold": table.fold.iloc[a] == table.fold.iloc[b],
        }
        if not row["tie"]:
            row["right"] = int(choice == ("A" if truth[a] < truth[b] else "B"))
            row["centre_rule"] = 0.5 + 0.5 * np.sign((q[2, 3] - r[2, 3]) * (truth[b] - truth[a]))
            if row["same_fold"]:
                row["learner"] = 0.5 + 0.5 * np.sign(
                    (table.electrical_estimate.iloc[b] - table.electrical_estimate.iloc[a])
                    * (truth[b] - truth[a])
                )
        rec.append(row)
    df = pd.DataFrame(rec)
    df.to_csv(dest / "pair_checks.csv", index=False)
    valid = df[~df.tie & df.valid]
    both = valid.groupby("pair").filter(lambda v: len(v) == 2)
    same = both[both.same_fold]
    return {
        "pairs": len(order),
        "valid_views": len(valid),
        "complete_pairs": both.pair.nunique(),
        "first_correct": int(valid.loc[~valid.reversed, "right"].sum()),
        "reversed_correct": int(valid.loc[valid.reversed, "right"].sum()),
        "consistency": int((both.groupby("pair").chose_A.sum() == 1).sum()),
        "a_choices": int(valid.chose_A.sum()),
        "right": float(valid.right.mean()),
        "rule": float(valid.centre_rule.mean()),
        "exact_cells": int(df.read_cells.sum()),
        "cells": len(df) * 2,
        "both_read": int(df.both_read.sum()),
        "same_fold_pairs": same.pair.nunique(),
        "same_fold_reader": float(same.right.mean()),
        "same_fold_learner": float(same.learner.mean()),
    }
