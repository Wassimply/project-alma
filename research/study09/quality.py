"""Existing-well screens. Run as python -m research.study09.quality freeze, then score."""

import argparse
import hashlib
import json

import numpy as np
import pandas as pd
import pypdf
import sklearn

from research.fieldbench.benchmark import auc, estimate
from research.study09 import quality_sources as src

OUT = src.ROOT / "results/groundwater/study09"
PRIVATE = src.CACHE / "quality_predictions.json"
LIMITS = {"tds": 2000, "ec": 3000}


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, indent=2) + "\n"


def fingerprint(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def share(scores):
    """Expected inclusion probabilities over uniform tie breaks at the top-quarter cutoff."""
    scores = np.asarray(scores, float)
    if scores.ndim != 1 or len(scores) < 4 or not np.isfinite(scores).all():
        raise ValueError("Invalid scores")
    k = (len(scores) + 3) // 4
    cutoff = np.sort(scores)[-k]
    fixed = scores > cutoff
    tied = scores == cutoff
    return fixed.astype(float) + tied * (k - int(fixed.sum())) / int(tied.sum())


def predict(train, features, target):
    """No test labels are accepted. Rules output a preference score only."""
    cols = ["depth"] if target == "tds" else ["depth", "elevation"]
    if list(features) != cols:
        raise ValueError("Unexpected predictors")
    y = train[target].to_numpy(float)
    hit = (y <= LIMITS[target]).astype(float)
    depth = features.depth.to_numpy(float)
    rankings = {"uniform": np.zeros(len(depth)), "deeper": depth, "shallower": -depth}
    if target == "ec":
        rankings["higher"] = features.elevation.to_numpy(float)
    predictions = {name: {"score": score.tolist()} for name, score in rankings.items()}
    predictions["uniform"] = {
        "score": [float(hit.mean())] * len(depth),
        "amount": [float(np.median(y))] * len(depth),
    }
    groups = [["depth"]]
    if target == "ec":
        groups += [["elevation"], cols]
    for subset in groups:
        for percentile in [False, True]:
            name = ("relative_" if percentile else "raw_") + "_".join(subset)
            a, b = train[subset], features[subset]
            if percentile:
                a, b = a.rank(pct=True), b.rank(pct=True)
            predictions[name] = {
                "score": estimate(a, b, hit).tolist(),
                "amount": np.expm1(estimate(a, b, np.log1p(y))).tolist(),
            }
    return predictions


def freeze(train, predictors):
    doc = {
        "protocol_sha256": src.sha(src.HERE / "quality_protocol.md"),
        "sources": {file: sha for file, (_, sha) in src.FILES.items()},
        "versions": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "pypdf": pypdf.__version__,
            "scikit_learn": sklearn.__version__,
        },
        "training_n": len(train),
        "training_depth_limits_m": [float(train.depth.min()), float(train.depth.max())],
        "surveys": {},
    }
    for name, (target, total, features) in predictors.items():
        low, high = doc["training_depth_limits_m"]
        doc["surveys"][name] = {
            "target": target,
            "rows": total,
            "included": len(features),
            "outside_training_depth": int((~features.depth.between(low, high)).sum()),
            "predictor_sha256": fingerprint(features.values.tolist()),
            "predictions": predict(train, features, target),
        }
    return doc


def pair_score(amount, score):
    """Among pairs with unequal observed concentrations, higher preference favors lower values."""
    i, j = np.where(amount[:, None] < amount[None, :])
    if not len(i):
        return None
    return float(np.mean((score[i] > score[j]) + 0.5 * (score[i] == score[j])))


def evaluate(amount, limit, predictions):
    amount = np.asarray(amount, float)
    if not np.isfinite(amount).all() or not (amount > 0).all():
        raise ValueError("Invalid outcome")
    y = (amount <= limit).astype(int)
    weights = {name: share(p["score"]) for name, p in predictions.items()}
    result = {"screen": limit, "passes": int(y.sum()), "quota": (len(y) + 3) // 4, "methods": {}}
    for name, p in predictions.items():
        score = np.asarray(p["score"])
        w = weights[name]
        fixed = w == 1
        ties = (w > 0) & (w < 1)
        remaining = result["quota"] - int(fixed.sum())
        hits = int(y[fixed].sum())
        ties_pass = int(y[ties].sum())
        m = {
            "expected_hits": float(w @ y),
            "possible_hits": [
                hits + max(0, remaining - int(ties.sum()) + ties_pass),
                hits + min(remaining, ties_pass),
            ],
            "distinct_scores": len(np.unique(score)),
            "pair_order": pair_score(amount, score),
            "auc": auc(y, score),
            "shared_weight_with_raw_depth": float(np.minimum(w, weights["raw_depth"]).sum()),
        }
        if "amount" in p:
            m["mae"] = float(np.mean(np.abs(amount - np.asarray(p["amount"]))))
            m["brier"] = float(np.mean((score - y) ** 2))
        result["methods"][name] = m
    return result


def summarize(locked, tables):
    """Score an unchanged source and feature list. Only aggregates reach the public file."""
    if locked["protocol_sha256"] != src.sha(src.HERE / "quality_protocol.md"):
        raise ValueError("Protocol changed")
    if locked["sources"] != {file: sha for file, (_, sha) in src.FILES.items()}:
        raise ValueError("Sources changed")
    if set(locked["surveys"]) != set(tables):
        raise ValueError("Cohorts changed")
    report = {k: v for k, v in locked.items() if k != "surveys"}
    report["predictions_sha256"] = fingerprint(locked)
    report["surveys"] = {}
    for name, (target, total, table) in tables.items():
        record = locked["surveys"][name]
        if (
            target != record["target"]
            or total != record["rows"]
            or fingerprint(table.drop(columns=target).values.tolist()) != record["predictor_sha256"]
        ):
            raise ValueError(f"Predictor mismatch for {name}")
        report["surveys"][name] = {k: v for k, v in record.items() if k != "predictions"}
        report["surveys"][name].update(
            evaluate(table[target], LIMITS[target], record["predictions"])
        )
    report["by_screen"] = {}
    for target in LIMITS:
        groups = [v for v in report["surveys"].values() if v["target"] == target]
        n = sum(g["included"] for g in groups)
        k = sum(g["quota"] for g in groups)
        hits = {
            method: sum(g["methods"][method]["expected_hits"] for g in groups)
            for method in groups[0]["methods"]
        }
        report["by_screen"][target] = {
            "included": n,
            "quota": k,
            "passes": sum(g["passes"] for g in groups),
            "expected_hits": hits,
            "units": "mg/L" if target == "tds" else "µS/cm",
        }
    return report


def run(action):
    src.check_files(fetch=action == "fetch")
    if action == "fetch":
        return
    tables = src.target_tables()
    if action == "freeze":
        models = freeze(
            src.train_table(),
            {k: (target, n, data.drop(columns=target)) for k, (target, n, data) in tables.items()},
        )
        if PRIVATE.exists() and PRIVATE.read_text() != encode(models):
            raise FileExistsError(
                "Previous freeze differs, retain it and version any new experiment"
            )
        PRIVATE.write_text(encode(models))
        print("Prediction SHA-256", fingerprint(models))
        return
    if action != "score":
        raise ValueError(action)
    report = summarize(json.loads(PRIVATE.read_text()), tables)
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "quality.json").write_text(encode(report))
    print(encode(report["by_screen"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["fetch", "freeze", "score"])
    run(parser.parse_args().action)
