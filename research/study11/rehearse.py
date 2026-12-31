"""Engineering rehearsal using ONLY the previously scored Study 09 Tanzania archive.

Verify the original locks, then stress test common unknowns, ties and integer
costs. This is a retrospective accounting exercise, never a new validation.
"""
import argparse
import itertools
import json
from pathlib import Path
from statistics import mean

from research.study11.benchmark import bounds, require, prefix, sha

ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / "results/groundwater/study11/rehearsal.json"
OLD = ROOT / "results/groundwater/study09/tanzania.json"
CACHE = ROOT / "data/cache/study09/tanzania"
LOCK = "c73f2dfe4e18b49f7cce744e2b5e9efc17807549938a194cbf5b9f5e99ffb9c8"


def run():
    old = json.loads(OLD.read_bytes())
    frozen = (CACHE/"locked.json").read_bytes()
    require(sha(frozen) == old["prediction_lock_sha256"] == LOCK, "Prediction mismatch")
    saved = json.loads(frozen)
    from research.study09 import tanzania as orig
    require(sha(orig.PLAN.read_bytes()) == orig.PLAN_HASH, "Study 09 changed")
    # Repeat source checks, record linkage and fits without replacing the original lock.
    records, exclusions, sources = orig.extract(False)
    require(sources == saved["audit"]["sources"] and exclusions == saved["audit"]["excluded"],
            "Source or selection changed")
    rows = (json.dumps(records, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    require(sha(rows) == saved["rows_sha256"], "Source extraction changed")
    folds = orig.predict(records, "encounter")
    require(folds == saved["predictions"]["within_100m_encounter"], "Fitted scores changed")
    eligible = [f for f in folds if len(f["indices"]) >= 4]
    require([len(f["indices"]) for f in eligible] == [4, 4, 4], "New quota design needed")
    targets = {i: r["encounter"] for i, r in enumerate(records)}

    def compare(budget, fee):
        groups = []
        for f in eligible:
            # Enumerate every shared tie order rather than selecting a favorable one.
            trials = []
            for perm in itertools.permutations(range(4)):
                def pick(name, cost):
                    order = sorted(perm, key=lambda i: -f["pred"][name][i])
                    rows = [{"id": f["indices"][i], "attempt_cost": 100} for i in order]
                    return prefix(rows, budget, cost)
                x, y = pick("combined", fee), pick("terrain", 0)
                lo, hi = bounds(x, y, targets)
                trials.append([len(x), len(y), len(set(x) & set(y)), lo, hi])
            groups.append([mean(c) for c in zip(*trials)])
        a, b, same, lo, hi = [sum(c) for c in zip(*groups)]
        return dict(budget_per_group=budget, survey_fee_per_candidate=fee,
                    electrical_plus_terrain_slots=a, terrain_slots=b,
                    shared_slots=same, incremental_encounters=[lo, hi])

    return {"role": "Previously seen Study 09 observations. Retrospective pipeline check only.",
            "source_lock": LOCK, "source_rows": saved["rows_sha256"], "attempts": len(orig.LOG_DATES),
            "linked": len(records), "eligible_groups": len(eligible), "quota_candidates": 12,
            "ties_per_group": 24, "unit_attempt_cost": 100,
            "scenario": "Fictional costs. All four candidates surveyed. Full tie enumeration.",
            "scenarios": [compare(b, f) for b in (110, 220) for f in (0, 1, 2, 3, 5, 6, 10)]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--save", action="store_true", help="Update the aggregate development fixture")
    args = cli.parse_args()
    out = run()
    if args.save:
        RESULT.write_text(json.dumps(out, indent=2) + "\n")
    else:
        require(out == json.loads(RESULT.read_bytes()), "Study 11 rehearsal changed")
    print(out["role"], out["quota_candidates"], "candidates.", len(out["scenarios"]), "scenarios.")
