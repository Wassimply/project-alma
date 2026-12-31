"""Study 09B. JICA Tanzania report audit, regional prediction lock, then descriptive scores.

Fetch the three published reports and terrain into the ignored cache with --fetch.
Use --prepare before --score. Only aggregate results leave that cache.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import re
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / "data/cache/study09/tanzania"
OUT = ROOT / "results/groundwater/study09/tanzania.json"
PLAN = HERE / "tanzania_protocol.md"
PLAN_HASH = "854682b516e1401b4111d1e73fd6861774cb13674fe3c4251007aa798a90bd80"
LOCK = CACHE / "locked.json"
# Exact local lock before first scoring. Changed extracts or predictions require a new audit.
LOCK_HASH = "c73f2dfe4e18b49f7cce744e2b5e9efc17807549938a194cbf5b9f5e99ffb9c8"
REPORTS = {
    "ch5": ("11873395_02", "173bccc9de7ce91bc2730b39b15b1379078948ec17a979fa097e73fc80b17fea"),
    "ch6": ("11873395_03", "a3758ff614f0b3594dea232ac8da6be3e886cef63b80f438b08bc571a9a8cad6"),
    "db6": ("11873403_06", "b20c203343adba4cb282cb86e6c6f9dd0bb9084530bf591f88364bf2748342fc"),
}
# Double columns of Data Book F, PDF pp. 2–16, read left to right.
# These are dates printed on the drilling logs, not inferred from registration numbers.
LOG_DATES = """
20061016 20061011 20060918 20060831 20061011 20060824 20060802 20061008
20061030 20060730 20060814 20061101 20061022 20061029 20061011 20061106
20061212 20060831 20060910 20061220 20070814 20070907 20071027 -
20070804 20070710 20070721 20070912 20070817 20061220
""".split()
# Bounds checked visually against the log headers for all within-radius links.
# Source order, no private locations. None had an additional offset above 100 m.
# Two narrative choices (pp. 83 and 93) differ from the closest station code.
CONFLICT_PAGES = {83, 93}
TILE_ROOT = "https://s3.amazonaws.com/elevation-tiles-prod/skadi"
XY = r"(\d{2}\.\d{5}) (-\d\.\d{5})"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def obtain(path, url, fetch, expected=None):
    if not path.exists() and fetch:
        tmp = path.with_suffix(".part")
        subprocess.run(["curl", "-fsSL", "--max-time", "120", url, "-o", str(tmp)], check=True)
        if expected and digest(tmp) != expected:
            raise ValueError("JICA source changed, review before using the hand-checked dates")
        tmp.replace(path)
    if expected and digest(path) != expected:
        raise ValueError(f"Source mismatch for {path.name}")


def distance_m(a, b):
    lon, lat, lon2, lat2 = map(math.radians, [*a, *b])
    h = (math.sin((lat2 - lat) / 2) ** 2 +
         math.cos(lat) * math.cos(lat2) * math.sin((lon2 - lon) / 2) ** 2)
    return 12742000 * math.asin(math.sqrt(h))


def profile(layers):
    """Exact thickness-weighted log10 means of layer resistivity in ten-metre bands."""
    resistivity = np.array(layers[::2])
    depths = np.array(layers[1::2])
    if (len(depths) + 1 != len(resistivity) or np.any(resistivity <= 0)
            or np.any(np.diff(np.r_[0, depths]) <= 0) or not np.isfinite(layers).all()):
        raise ValueError("Invalid electrical layers")
    points = np.r_[0, depths, np.inf]
    edge = np.arange(10, 100, 10)[:, None]
    overlap = np.minimum(edge + 10, points[1:]) - np.maximum(edge, points[:-1])
    return (np.maximum(overlap, 0) @ np.log10(resistivity) / 10).tolist()


def tile(west, south, sources, fetch):
    label = f"S{abs(south):02d}E{west:03d}"
    path = CACHE / (label + ".hgt.gz")
    obtain(path, f"{TILE_ROOT}/{label[:3]}/{path.name}", fetch)
    sources.add(digest(path))
    with gzip.open(path) as f:
        z = np.frombuffer(f.read(), dtype=">i2").reshape(3601, 3601)
    return z


def terrain(xy, sources, fetch):
    lon, lat = xy
    west, south = math.floor(lon), math.floor(lat)
    i, j = round((south + 1 - lat) * 3600), round((lon - west) * 3600)
    # Read seamlessly over integer degree boundaries. Adjacent HGT tiles share one row.
    z = np.full((101, 101), -32768, dtype=np.int16)
    dr, dc = np.arange(-50, 51) + i, np.arange(-50, 51) + j
    for ri in np.unique(dr // 3600):
        for ci in np.unique(dc // 3600):
            h = tile(west + ci, south - ri, sources, fetch)
            r, c = dr // 3600 == ri, dc // 3600 == ci
            z[np.ix_(r, c)] = h[np.ix_(dr[r] % 3600, dc[c] % 3600)]
    if z[50, 50] < -32000:
        raise ValueError("Missing DEM sample")
    i = j = 50
    centre = float(z[i, j])
    out = [centre]
    for n in [15, 50]:
        window = z[i-n:i+n+1, j-n:j+n+1]
        values = window[window > -32000].astype(float)
        out.extend([float(centre - values.mean()), float(values.std())])
    return out


def extract(fetch):
    from pypdf import PdfReader
    sources, tiles = {}, set()
    for key, (name, sha) in REPORTS.items():
        url = f"https://openjicareport.jica.go.jp/pdf/{name}.pdf"
        obtain(CACHE / (key + ".pdf"), url, fetch, sha)
        sources[key] = {"url": url, "sha256": sha}
    geo = PdfReader(CACHE / "ch5.pdf")
    hydro = PdfReader(CACHE / "ch6.pdf")
    ves = {}
    for page in geo.pages[53:57]:
        for line in page.extract_text().splitlines():
            code = re.search(r"\bT-(\d+)-(\d+)", line)
            point = re.search(XY + r" +\d+ +(\d{4}/\d+/\d+) +(.*)$", line)
            if code and point:
                x, y, day, values = point.groups()
                ves.setdefault(int(code[1]), []).append({
                    "code": code[0], "xy": (float(x), float(y)),
                    "survey": datetime.strptime(day, "%Y/%m/%d").strftime("%Y%m%d"),
                    "layers": list(map(float, values.split())),
                })
    holes = re.findall(r"(?m)^TD-(\d+) (\w+) [^\n]*?" + XY + r" [^\n]+? (\S+)\s*$",
                       hydro.pages[2].extract_text())
    if len(holes) != len(LOG_DATES):
        raise ValueError("Check the coordinates table")
    reports = "\n".join(p.extract_text() for p in hydro.pages[9:24])
    logs = re.split(r"Borehole\s+No\.\s*TD-\d+\s*", reports)[1:]
    table = "\n".join(p.extract_text() for p in hydro.pages[35:37])
    entries = re.split(r"(?m)^TD-\d+ ", table)[1:]
    if len(logs) != 30 or len(entries) != 30:
        raise ValueError("Check the drilling narratives and pumping table")
    exclusions = Counter()
    rows = []
    for j, (i, area, x, y, water) in enumerate(holes):
        if j + 1 != int(i):
            raise ValueError("Source order changed")
        xy = float(x), float(y)
        candidates = ves.get(j + 1, [])
        if not candidates:
            exclusions["no_test_profile"] += 1
            continue
        station = min(candidates, key=lambda s: distance_m(xy, s["xy"]))
        gap = distance_m(xy, station["xy"])
        drill = LOG_DATES[j]
        if gap > 100:
            exclusions["beyond_100m"] += 1
            continue
        if 65 + j in CONFLICT_PAGES:
            exclusions["conflicting_station"] += 1
            continue
        if drill == "-" or station["survey"] >= drill:
            exclusions["chronology"] += 1
            continue
        text = " ".join(logs[j].lower().split())
        pump = re.search(r"(?:[\d.]+E[+-]\d+\s+){3}[\d.]+\s+([\d.]+)", entries[j])
        flow = float(pump[1]) if pump else None
        found = bool(flow or re.search(r"water strikes? (?:were|was|are|is) found", text))
        dry = "groundwater was not found" in text
        level = water != "-"
        if (not level) != bool(re.search(r"water level\s*:\s*no", text)):
            raise ValueError("Conflicting water-level summaries")
        if (found and not level) or (dry and level):
            raise ValueError("Conflict between narrative and drilling table")
        rows.append(dict(xy=xy, survey=station["survey"], date=drill,
                         area=area.replace("Manyana", "Manyara"),
                         exact=gap == 0, gap=gap, terrain=terrain(xy, tiles, fetch),
                         ves=profile(station["layers"]), flow=flow,
                         encounter=1 if found else (0 if dry else None), level=int(level)))
    sources["terrain"] = {"url_root": TILE_ROOT, "compressed_tile_sha256": sorted(tiles)}
    return rows, dict(exclusions), sources


def estimate(features, y, train, test):
    if not len(train):
        raise ValueError("No training labels")
    if np.unique(y[train]).size == 1:
        return np.full(len(test), y[train][0])
    # Newer scikit-learn uses alpha = 1/C.
    regularization = {"alpha": 10.0} if "alpha" in LogisticRegression().get_params() else {"C": 0.1}
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, **regularization))
    model.fit(features[train], y[train])
    return model.predict_proba(features[test])[:, 1]


def predict(rows, target, time_split=False):
    heights = np.array([r["terrain"] for r in rows])
    electrical = np.array([r["ves"] for r in rows])
    labels = np.array([r[target] for r in rows], dtype=float)
    areas = np.array([r["area"] for r in rows])
    years = np.array([r["date"][:4] for r in rows])
    groups = ["2007"] if time_split else sorted(set(areas))
    result = []
    for group in groups:
        if time_split:
            test, train = years == group, years == "2006"
        else:
            test, train = areas == group, areas != group
        test = np.flatnonzero(test)
        train = np.array([
            i for i in np.flatnonzero(train & np.isfinite(labels))
            if all(distance_m(rows[i]["xy"], rows[j]["xy"]) >= 5000 for j in test)
        ], dtype=int)
        models = {"terrain": heights, "electrical": electrical,
                  "combined": np.column_stack((heights, electrical))}
        pred = {name: estimate(feats, labels, train, test).round(12).tolist()
                for name, feats in models.items()}
        pred["uniform"] = [0.0] * len(test)
        pred["lower_relief"] = (-heights[test, 3]).tolist()
        pred["more_conductive"] = (-electrical[test].mean(axis=1)).tolist()
        result.append({"indices": test.tolist(), "pred": pred, "train": len(train),
                       "one_class": np.unique(labels[train]).size == 1})
    return result


def picks(scores):
    """Expected selection weights when all ties at the cutoff are equally likely."""
    s = np.array(scores)
    quota = math.ceil(len(s) / 4)
    threshold = np.sort(s)[-quota]
    picked = (s > threshold).astype(float)
    tied = s == threshold
    picked[tied] = (quota - picked.sum()) / tied.sum()
    return picked


def bounds(weights, outcomes):
    """A common unresolved site's status is shared by both compared lists."""
    delta, y = np.array(weights), np.array(outcomes, dtype=float)
    missing = delta[~np.isfinite(y)]
    known = np.nansum(delta * y)
    return [float(known + np.minimum(missing, 0).sum()),
            float(known + np.maximum(missing, 0).sum())]


def summarize(folds, y):
    y = np.array(y, dtype=float)
    names = folds[0]["pred"].keys()
    stats = {n: {"hits": np.zeros(2), "auc": [], "squared_errors": []} for n in names}
    gain = {n: np.zeros(2) for n in ["terrain", "more_conductive"]}
    selected = candidates = known_tests = 0
    sizes = []
    for fold in folds:
        labels = y[fold["indices"]]
        mask = np.isfinite(labels)
        known_tests += int(mask.sum())
        if len(labels) >= 4:
            sizes.append(len(labels))
            candidates += len(labels)
            selected += math.ceil(len(labels) / 4)
        for name, scores in fold["pred"].items():
            score = np.array(scores)
            if name in ("terrain", "electrical", "combined"):
                stats[name]["squared_errors"].extend((score[mask] - labels[mask]) ** 2)
            if np.unique(labels[mask]).size == 2:
                stats[name]["auc"].append(roc_auc_score(labels[mask], score[mask]))
            if len(labels) >= 4:
                stats[name]["hits"] += bounds(picks(score), labels)
                if name in gain:
                    gain[name] += bounds(picks(fold["pred"]["combined"]) - picks(score), labels)

    def mean(items):
        return round(float(np.mean(items)), 5) if items else None

    return {
        "folds": len(folds),
        "single_class_training_folds": sum(int(f["one_class"]) for f in folds),
        "test_sites": sum(len(f["indices"]) for f in folds),
        "test_labels": known_tests,
        "shortlist_group_sizes": sorted(sizes),
        "candidates": candidates,
        "selected": selected,
        "mixed_label_groups_for_auc": len(stats["terrain"]["auc"]),
        "methods": {n: {"expected_hit_bounds": d["hits"].round(5).tolist() if selected else None,
                        "mean_group_auc": mean(d["auc"]), "brier": mean(d["squared_errors"])}
                    for n, d in stats.items()},
        "combined_minus_hits": {n: v.round(5).tolist() if selected else None for n, v in gain.items()}
    }


def write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n")


def prepare(fetch=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    if digest(PLAN) != PLAN_HASH:
        raise ValueError("Pilot protocol has changed")
    rows, excluded, sources = extract(fetch)
    lock = {}
    for case, pool in (("within_100m", rows), ("exact", [a for a in rows if a["exact"]])):
        for target in ("encounter", "level"):
            key = f"{case}_{target}"
            lock[key] = predict(pool, target)
            if case == "within_100m":
                lock[f"chronological_{target}"] = predict(pool, target, time_split=True)
    audit = {"sources": sources, "protocol_sha256": PLAN_HASH, "excluded": excluded,
             "matched": len(rows), "exact_coordinates": sum(r["exact"] for r in rows),
             "drilling_attempts": len(LOG_DATES),
             "regions": len(set(r["area"] for r in rows)),
             "max_offset_m": round(max(r["gap"] for r in rows), 2),
             "min_lead_days": min((datetime.strptime(r["date"], "%Y%m%d") -
                                   datetime.strptime(r["survey"], "%Y%m%d")).days for r in rows)}
    write(CACHE / "matched.json", rows)
    write(LOCK, {"audit": audit, "rows_sha256": digest(CACHE / "matched.json"), "predictions": lock})
    print("Prediction lock", digest(LOCK))


def score():
    if digest(LOCK) != LOCK_HASH:
        raise ValueError("Predictions changed. Review source hashes and dependency versions.")
    stored = json.loads(LOCK.read_text())
    if digest(CACHE / "matched.json") != stored["rows_sha256"] or digest(PLAN) != PLAN_HASH:
        raise ValueError("Cohort or protocol changed after prediction lock")
    rows = json.loads((CACHE / "matched.json").read_text())
    summaries = {}
    for name, folds in stored["predictions"].items():
        pool = [r for r in rows if r["exact"]] if name.startswith("exact_") else rows
        target = name.split("_")[-1]
        summaries[name] = summarize(folds, [r[target] for r in pool])
    counts = Counter(r["encounter"] for r in rows)
    flow = [r["flow"] for r in rows if r["flow"] is not None]
    result = {
        "study": "09B partial electrical pilot, Tanzania",
        "decision": "Exploratory only. No field advancement.",
        "audit": stored["audit"], "prediction_lock_sha256": digest(LOCK),
        "implementation_sha256": digest(Path(__file__)),
        "labels": {"confirmed_water": counts[1], "explicit_no_groundwater": counts[0],
                   "unresolved": counts[None], "positive_level": sum(r["level"] for r in rows),
                   "regions_with_confirmed_dry": len({r["area"] for r in rows if r["encounter"] == 0}),
                   "critical_yield_available": len(flow), "critical_yield_range_m3_h": [min(flow), max(flow)]},
        "comparisons": summaries,
        "limits": [
            "One campaign. No independent survey replication or verified survey cost.",
            "Water at attained depth only. An absent water level alone is unresolved for discovery.",
            "Location, dates and selected stations checked against published tables and drilling logs.",
            "Interpreted layer version history and historical availability of terrain not verified.",
            "No collocated three-axis recording. Vertical profiles cannot test lateral anomaly width.",
            "Hit bounds reflect missing outcomes, not confidence intervals. Selection averages over ties."
        ]
    }
    write(OUT, result)
    print("Aggregate result", OUT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--prepare", action="store_true")
    modes.add_argument("--score", action="store_true")
    parser.add_argument("--fetch", action="store_true", help="Acquire missing sources during preparation")
    options = parser.parse_args()
    if options.prepare:
        prepare(options.fetch)
    else:
        score()
