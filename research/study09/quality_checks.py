"""Post hoc robustness checks. Keep results separate from the first transfer test."""

import argparse
import json
import re
import subprocess

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from research.study09 import quality as q
from research.study09 import quality_sources as src

URL = "https://mdpi-res.com/d_attachment/sustainability/sustainability-18-00603/article_deploy/sustainability-18-00603.pdf"
DIGEST = "622589244ceba037b7fa0d3608ccd7f88c608a81e23957ffbd649be531e0c98a"
PRIVATE = src.CACHE / "check_predictions.json"
LIMIT = q.LIMITS["ec"]


def load_data():
    if src.sha(src.CACHE / "mosul.pdf") != DIGEST:
        raise ValueError("Unexpected Mosul PDF")
    a = src.numbered("ouss", 6, 7, 8)
    src.check_ids(a, 70)
    d = pd.DataFrame(
        [
            (float(r[3]), float(r[1]), float(r[6]) * 1000 if r[6] != "nd" else np.nan)
            for r in a
            if "nd" not in [r[1], r[3]]
        ],
        columns=["depth", "elevation", "ec"],
    )
    locations = [row for row in src.lines("mosul", 4) if re.match("^W[1-8] ", row)]
    if [int(row[1]) for row in locations] != list(range(1, 9)):
        raise ValueError("Check Mosul location order")
    depth = [float(re.search(r"(?:Domestic|Agricultural) (\d+) ", line)[1]) for line in locations]
    survey = [line.split() for line in src.lines("mosul", 8, 9) if re.match("^W[1-8] Mean ", line)]
    if len(depth) != 8 or [int(row[0][1]) for row in survey] != list(range(1, 9)) * 4:
        raise ValueError("Check Mosul table order")
    campaigns = np.array([float(r[3]) for r in survey]).reshape(4, 8)
    return d, pd.DataFrame({"depth": depth}), campaigns


def summary(amount, methods, cutoff):
    amount = np.array(amount, float)
    ok = np.isfinite(amount)
    result = {}
    for name, m in methods.items():
        w = q.share(m["score"])
        low = float(w @ (amount <= cutoff))
        high = low + float(w[~ok].sum())
        result[name] = {"lower": low, "upper": high}
    return {
        "n": len(amount),
        "quota": (len(amount) + 3) // 4,
        "passes": int((amount <= cutoff).sum()),
        "unknown": int((~ok).sum()),
        "hits": result,
    }


def paired_bounds(amount, methods, cutoff):
    """Give each unresolved outcome the same status under both methods."""
    amount = np.asarray(amount, float)
    missing = ~np.isfinite(amount)
    weights = {name: q.share(m["score"]) for name, m in methods.items()}
    result = {}
    for key in ["uniform", "deeper", "higher", "raw_depth"]:
        delta = weights["relative_depth"] - weights[key]
        known = float(delta @ (amount <= cutoff))
        result[key] = {
            "lower": known + float(np.minimum(delta[missing], 0).sum()),
            "upper": known + float(np.maximum(delta[missing], 0).sum()),
        }
    return result


def run(action):
    if action == "fetch" and not (src.CACHE / "mosul.pdf").exists():
        src.CACHE.mkdir(exist_ok=True, parents=True)
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "120", URL, "-o", str(src.CACHE / "mosul.pdf")],
            check=True,
        )
    src.check_files()
    d, x, campaigns = load_data()
    if action == "fetch":
        return
    original = json.loads(q.PRIVATE.read_text())
    if (
        q.fingerprint(original)
        != json.loads((q.OUT / "quality.json").read_text())["predictions_sha256"]
    ):
        raise ValueError("First analysis changed")
    if action == "freeze":
        train = src.train_table()
        # Fit the same depth models as the EC experiment, using no other inputs.
        hit = (train.ec.to_numpy() <= LIMIT).astype(float)
        scores = {
            "uniform": np.zeros(len(x)),
            "deeper": x.depth.to_numpy(),
            "shallower": -x.depth.to_numpy(),
        }
        for key, relative in [("raw_depth", False), ("relative_depth", True)]:
            a, b = train[["depth"]], x
            if relative:
                a, b = a.rank(pct=True), b.rank(pct=True)
            scores[key] = q.estimate(a, b, hit)
        locked = {
            "protocol_sha256": src.sha(src.HERE / "quality_checks.md"),
            "parent_sha256": q.fingerprint(original),
            "mosul_sha256": DIGEST,
            "oussja": q.predict(train, d[["depth", "elevation"]], "ec"),
            "mosul": {k: {"score": v.tolist()} for k, v in scores.items()},
        }
        if PRIVATE.exists() and PRIVATE.read_text() != q.encode(locked):
            raise ValueError("Existing freeze differs")
        PRIVATE.write_text(q.encode(locked))
        print(q.fingerprint(locked))
        return
    frozen = json.loads(PRIVATE.read_text())
    if (
        frozen["parent_sha256"] != q.fingerprint(original)
        or frozen["protocol_sha256"] != src.sha(src.HERE / "quality_checks.md")
        or frozen["mosul_sha256"] != DIGEST
    ):
        raise ValueError("Changed sources or protocol")
    complete = d.dropna()
    if (
        q.fingerprint(complete[["depth", "elevation"]].values.tolist())
        != original["surveys"]["Oussja"]["predictor_sha256"]
    ):
        raise ValueError("Unexpected change to complete cases")
    result = {
        "status": "exploratory_after_initial_comparison",
        "predictions_sha256": q.fingerprint(frozen),
        "protocol_sha256": frozen["protocol_sha256"],
        "parent_sha256": frozen["parent_sha256"],
        "mosul_sha256": DIGEST,
        "oussja_missing": summary(d.ec, frozen["oussja"], LIMIT),
        "oussja_relative_depth_minus_comparator": paired_bounds(d.ec, frozen["oussja"], LIMIT),
        "oussja_sensitivity": {
            str(k): summary(complete.ec, original["surveys"]["Oussja"]["predictions"], k)
            for k in (2700, 3300)
        },
        "oussja_depth_elevation_spearman": float(
            spearmanr(complete.depth, complete.elevation).statistic
        ),
        "oussja_overlap_deep_high": float(
            np.minimum(q.share(complete.depth), q.share(complete.elevation)).sum()
        ),
        "mosul": {
            key: summary(y, frozen["mosul"], LIMIT)
            for key, y in zip(
                ["winter_2022", "summer_2022", "winter_2023", "summer_2023"], campaigns, strict=True
            )
        },
    }
    (q.OUT / "quality_checks.json").write_text(q.encode(result))


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("action", choices=["fetch", "freeze", "score"])
    run(args.parse_args().action)
