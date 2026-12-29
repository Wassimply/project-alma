"""Exploratory quality flag chosen after the comparison. No new inference."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parents[3] / "results/groundwater/fieldbench/astra"


def counts(df, flag):
    ok = (df.curve_hz / df.reference - 1).abs() <= 0.2
    return {
        "stations": len(df),
        "flagged": int(flag.sum()),
        "misses": int((~ok).sum()),
        "flagged_misses": int((flag & ~ok).sum()),
        "accepted": int((~flag).sum()),
        "accepted_hits": int((ok & ~flag).sum()),
        "unflagged_rule_hits": int((((df.prominence / df.reference - 1).abs() <= 0.2) & ~flag).sum()),
    }


def main():
    results = {}
    for name in ("jangany", "new_york"):
        df = pd.read_csv(D / (name + ".csv"))
        flag = np.maximum(df.curve_hz / df.prominence, df.prominence / df.curve_hz) > 1.2
        results[name] = counts(df, flag)
        results[name]["areas"] = {k: counts(d, flag.loc[d.index]) for k, d in df.groupby("region")}
        print(name, {k: v for k, v in results[name].items() if k != "areas"})
    (D / "review.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
