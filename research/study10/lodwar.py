"""Lodwar data feasibility check, exploratory. No training or predictions for new sites.

Tanui, Olago, Ouma & Kuria (2024). University of Oxford, CC BY-SA 4.0.
https://doi.org/10.5287/ora-zbpp6env0 and https://doi.org/10.5287/ora-dpbmr2yyr
Use Python 3.12 with numpy, pyproj and scipy. Only --fetch accesses public data.
"""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
from pyproj import Geod
from scipy.stats import spearmanr

SOURCES = {
    "ves": (
        "https://ora.ox.ac.uk/objects/uuid:5960f5b4-c2d1-4fdf-bd20-b5c4d9215cef/files/swm117r17z",
        "29062558b29cd6a2101cd4c446dd221ea32f231b5340cdb253aef826ae323c97",
    ),
    "quality": (
        "https://ora.ox.ac.uk/objects/uuid:3a3af141-8ed3-4468-aa3a-91f14efb3fcd/files/sr494vn04n",
        "1337ded918344316f31743c4222904427db41ef65402ba010b428fa7cc7f1dc4",
    ),
}


def workbook(name, fetch):
    """Read only the two pinned XLSX workbooks. Do not execute spreadsheet formulas."""
    url, expected = SOURCES[name]
    path = Path("data/cache/lodwar_check") / (name + ".xlsx")
    if fetch and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=30) as resp:
            body = resp.read()
        if hashlib.sha256(body).hexdigest() != expected:
            raise ValueError(f"Changed file {name}")
        path.write_bytes(body)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Changed file {name}")
    with ZipFile(path) as book:

        def read_xml(stem):
            return ElementTree.fromstring(book.read("xl/" + stem + ".xml"))

        strings = [
            "".join(t.text or "" for t in s.findall(".//{*}t"))
            for s in read_xml("sharedStrings")
        ]
        out = {}
        for k, sheet in enumerate(read_xml("workbook").findall(".//{*}sheet"), 1):
            rows = []
            for item in read_xml(f"worksheets/sheet{k}").findall(".//{*}row"):
                row = {}
                for cell in item.findall("{*}c"):
                    val = cell.findtext("{*}v")
                    if val is not None:
                        key = re.sub("[0-9]+", "", cell.get("r"))
                        row[key] = strings[int(val)] if cell.get("t") == "s" else val
                if row:
                    rows.append(row)
            out[sheet.get("name")] = rows
    return out


def row_values(rows, field):
    return np.array([float(row.get(field, "nan")) for row in rows])


def seasonal(pairs):
    x = row_values([r for r, _ in pairs], "V")
    y = row_values([r for _, r in pairs], "J")
    assert np.isfinite(x + y).all()
    return {
        "n": len(pairs),
        "spearman_field_vs_dry_ec": float(spearmanr(x, y).statistic),
        "at_most_3000_both": int(((x <= 3000) & (y <= 3000)).sum()),
        "above_3000_both": int(((x > 3000) & (y > 3000)).sum()),
        "same_class_by_threshold": {
            str(t): int(((x <= t) == (y <= t)).sum()) for t in (2700, 3000, 3300)
        },
    }


def audit(fetch=False):
    ves = workbook("ves", fetch)["VES Loc"][1:]
    chem = workbook("quality", fetch)
    wet = chem["Part 1_Wet season May 2018"][1:]
    dry = chem["Part 2_Dry season Feb 2019"][1:]
    assert (len(ves), len(wet), len(dry)) == (26, 94, 58)
    assert len({(i["D"], i["E"]) for i in ves}) == len(ves)
    assert all(len({i["A"] for i in rows}) == len(rows) for rows in (wet, dry))
    geolocated = [r for r in wet if r.get("N") and r.get("O")]
    lon, lat = [np.repeat(row_values(ves, k), len(geolocated)) for k in ("E", "D")]
    x, y = [np.tile(row_values(geolocated, k), len(ves)) for k in ("O", "N")]
    dist = Geod(ellps="WGS84").inv(lon, lat, x, y)[2].reshape(len(ves), -1)
    assert np.isfinite(dist).all()
    links = {}
    for radius in (25, 50, 100, 250, 500):
        hit = dist <= radius
        unique = hit & (hit.sum(axis=1)[:, None] == 1) & (hit.sum(axis=0) == 1)
        links[str(radius)] = {
            "pairs": int(hit.sum()),
            "soundings": int(hit.any(axis=1).sum()),
            "one_to_one": int(unique.sum()),
        }
    pairs = [(r, s) for r in wet for s in dry if r["A"] == s["A"] and r["J"] == s["C"]]
    stable = [
        (r, s)
        for r, s in pairs
        if not (r.get("B") and s.get("B")) or float(r["B"]) == float(s["B"])
    ]
    depth = row_values(wet, "B")
    field = row_values(wet, "V")
    idx = np.flatnonzero(depth > 0)
    k = (len(idx) + 3) // 4
    depth_picks = {}
    for label, sign in [("deepest", -1), ("shallowest", 1)]:
        scores = depth * sign
        cut = np.sort(scores[idx])[k - 1]
        assert int((scores[idx] <= cut).sum()) == k
        depth_picks[label] = int((field[idx[scores[idx] <= cut]] <= 3000).sum())
    return {
        "source_sha256": {k: v[1] for k, v in SOURCES.items()},
        "status": "Descriptive, reused field results. No confirmed survey-to-well links.",
        "electrical_locations": len(ves),
        "wet_sample_inventory": len(wet),
        "wet_sample_with_position": len(geolocated),
        "dry_rows": len(dry),
        "proximity_by_metres": links,
        "nearest_distances_m_rounded": np.sort(dist.min(axis=1))[:3]
        .round()
        .astype(int)
        .tolist(),
        "matched_type_counts": dict(Counter(r["J"] for r, _ in pairs)),
        "same_sample_name_and_type": seasonal(pairs),
        "excluding_disagreements_in_reported_depth": seasonal(stable),
        "wet_season_known_depth": {
            "n": len(idx),
            "at_most_3000": int((field[idx] <= 3000).sum()),
            "picks_per_rule": k,
            "at_most_3000_by_rule": depth_picks,
        },
        "dry_tds_within_0_1_of_0_62_times_ec": int(
            (np.abs(row_values(dry, "X") - 0.62 * row_values(dry, "J")) <= 0.1).sum()
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    print(json.dumps(audit(parser.parse_args().fetch), indent=2, allow_nan=False))
