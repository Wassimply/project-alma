"""Paired time-window repeatability. No hydrological labels."""

from catalog import CACHE, ROOT
from tunisia import STATIONS, DATES
import sys
import json

sys.path.insert(0, str(ROOT / "research/fusion"))
from signals import spectrum, F
import numpy as np
from obspy import read, UTCDateTime

OUT = ROOT / "results/groundwater/duration"
DURATIONS = [250, 600, 1740]
RATE = 100


def block(st, start):
    data = []
    for channel in ["HHN", "HHE", "HHZ"]:
        pieces = st.select(channel=channel).slice(start, start + 1800 - 1 / RATE)
        if len(pieces) != 1:
            return
        tr = pieces[0]
        if (
            tr.stats.sampling_rate != RATE
            or len(tr) != 1800 * RATE
            or abs(tr.stats.starttime - start) > 0.0051
        ):
            return
        data.append(tr)
    if (
        max(t.stats.starttime for t in data) - min(t.stats.starttime for t in data)
        > 0.001
    ):
        return
    a = np.stack([tr.data for tr in data], axis=1).astype("float64")
    if not np.isfinite(a).all() or not np.all(a.std(0) > 0):
        return
    result = {}
    for seconds in DURATIONS:
        i = (1800 - seconds - 40) * RATE // 2
        # The spectrum routine removes 20 s on each side, then uses whole 20 s segments.
        hv, _ = spectrum(a[i:-i], fs=RATE)
        result[seconds] = np.log(hv[F <= 20])
    return result


def diff(a, b, t):
    return float(np.median(abs(a[t] - b[t])))


def run():
    rows = []
    for date in DATES:
        curves = {}
        for site in STATIONS:
            p = CACHE / (site + date + ".mseed")
            if not p.exists():
                continue
            stream = read(str(p), format="MSEED")
            assert all(
                t.stats.station == site and t.stats.network == "TT" for t in stream
            )
            for n in range(12):
                c = block(stream, UTCDateTime(date) + n * 1800)
                if c is not None:
                    curves[site, n] = c
        for site in STATIONS:
            valid = [
                n
                for n in range(0, 12, 2)
                if (site, n) in curves and (site, n + 1) in curves
            ]
            row = {
                "station": site,
                "date": date,
                "valid_blocks": sum((site, n) in curves for n in range(12)),
                "hour_pairs": len(valid),
            }
            for t in DURATIONS:
                same = [diff(curves[site, n], curves[site, n + 1], t) for n in valid]
                other = [
                    diff(curves[site, n], curves[s, n + 1], t)
                    for n in valid
                    for s in STATIONS
                    if s != site and (s, n + 1) in curves
                ]
                row[str(t)] = float(np.median(same)) if same else None
                row["other_" + str(t)] = float(np.median(other)) if other else None
            rows.append(row)
            print(
                date,
                site,
                len(valid),
                [round(row[str(t)], 3) if valid else None for t in DURATIONS],
                flush=True,
            )
    good = [r for r in rows if r["hour_pairs"]]
    result = dict(
        days=rows,
        valid_hours=sum(r["hour_pairs"] for r in rows),
        improved=sum(r["1740"] < r["250"] for r in good),
        median_relative_drop=float(np.median([1 - r["1740"] / r["250"] for r in good])),
    )
    print(result["median_relative_drop"])
    (OUT / "stability.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    run()
