"""Run offline from verified public files plus the archived offline reader outputs."""

import argparse
import json
import platform

import numpy as np
import pandas as pd
import scipy
import sensors
import sklearn
import surveys
from fetch import CACHE, HERE, OUT, digest, verify


def config():
    files = [
        *sorted(HERE.glob("*.py")),
        HERE / "PROTOCOL.md",
        HERE / "sources.json",
        HERE / "scenes.json",
        OUT / "reader.json",
        OUT / "pairs.json",
        CACHE / "satellite.csv",
        CACHE / "inputs/index.csv",
    ]
    return {x.name: digest(x) for x in files if x.name not in ("report.py", "tests.py")}


def save(path, o):
    path.write_text(json.dumps(o, indent=2, allow_nan=False, default=lambda v: v.item()) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--include-australia", action="store_true", help="use trusted local Study 06 development cache"
    )
    parser.add_argument("--freeze", action="store_true", help="write first-run record without scoring")
    parser.add_argument(
        "--transfer", action="store_true", help="run the fixed California to Iraq comparison"
    )
    args = parser.parse_args()
    verify()
    snapshot = OUT / "design.json"
    if args.freeze:
        if snapshot.exists():
            raise ValueError("Design already recorded")
        save(snapshot, config())
        return
    initial = json.loads(snapshot.read_text())
    current = config()
    changed = [k for k, v in initial.items() if current.get(k) != v]
    if any(not k.endswith(".py") for k in changed):
        raise ValueError("Input or protocol changed: " + str(changed))
    if changed:
        print("Source changes since first design (see README):", changed)
    if args.transfer:
        result = surveys.transfer()
        save(OUT / "transfer.json", result)
        return
    result = {}
    for name, fn in [
        ("bagoue", surveys.bagoue),
        ("maysan", surveys.maysan_study),
        ("california", surveys.california),
        ("madagascar", sensors.madagascar),
        ("pair_checks", sensors.pair_checks),
    ]:
        print(name, flush=True)
        record = fn()
        if name == "maysan":
            result[name], result["maysan_unflagged"] = record
        elif name == "california":
            result[name], result["california_em"] = record
        else:
            result[name] = record
    save(OUT / "benchmarks.json", result)
    if args.include_australia:
        print("South Australia development only", flush=True)
        au, coverage = surveys.australian()
        save(OUT / "australia.json", {"australia": au, "coverage": coverage})
    save(
        OUT / "environment.json",
        {
            "python": platform.python_version(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "sklearn": sklearn.__version__,
            "sources": config(),
        },
    )
    print("Done")


if __name__ == "__main__":
    main()
