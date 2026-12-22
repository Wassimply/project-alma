"""Explore cross-date agreement while holding station and UTC time fixed."""

from itertools import combinations
from stability import (
    OUT,
    STATIONS,
    DATES,
    CACHE,
    DURATIONS,
    UTCDateTime,
    read,
    block,
    diff,
)
import json
import numpy as np


def run():
    rows = []
    for site in STATIONS:
        curves = {}
        for day in DATES:
            st = read(str(CACHE / (site + day + ".mseed")), format="MSEED")
            for t in range(12):
                c = block(st, UTCDateTime(day) + 1800 * t)
                if c:
                    curves[day, t] = c
        for day1, day2 in combinations(DATES, 2):
            slots = [
                t for t in range(12) if (day1, t) in curves and (day2, t) in curves
            ]
            row = {"station": site, "first": day1, "second": day2, "slots": len(slots)}
            for duration in DURATIONS:
                row[str(duration)] = float(
                    np.median(
                        [
                            diff(curves[day1, t], curves[day2, t], duration)
                            for t in slots
                        ]
                    )
                )
            rows.append(row)
    result = {
        "comparisons": rows,
        "improved": sum(r["1740"] < r["250"] for r in rows),
        "median_reduction": float(np.median([1 - r["1740"] / r["250"] for r in rows])),
    }
    (OUT / "repeats.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["improved"], result["median_reduction"], sum(r["slots"] for r in rows))


if __name__ == "__main__":
    run()
