"""Descriptive audit of interpreted VES layers and professional choices.

Reads only planning PDFs 53 and 131, never completion reports or outcomes.
The exploratory rule was specified after inspecting these two reports. It
measures agreement with a related interpretation, not predictive accuracy.
The per-candidate output belongs in the private cache only.

Document 131, PDF pp. 7 and 12 describe UTM 37N and the numerical inversions.
This extractor uses text tables with named VES and UTM coordinates only. The
depth and thickness summaries on pp. 40 and 53 are insufficient. We keep
Chapter 6 sequences intact, including local numbering restarts. A conflicting
station ID (p. 96), a two-station reference and a ranged target (p. 123) stay
out. The report itself warns of clay confounding in cluster 4 (p. 125).

Run after fetching planning reports:
    python3 -m research.study11.electrical

"""
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/study11/verify"
from .ethiopia import audit as inventory
# The report's tabulated layer inversions give modeled resistivity. Restrict
# to a single value at the deepest interval explicitly called an aquifer,
# saturated, a zone of saturation or water bearing. No reading of image-only
# curves, ranges, spacing-derived proxies, 'moist', 'wet' or 'waterlogged'.
# References are PDF page of station header + layer number, manually audited.
# Repeated VES codes can denote different profiles, so proximity is mandatory.
LAYERS = {
    (67, 8): 4, (67, 5): 3,
    (85, 10): 3, (85, 16): 4, (85, 12): 4,
    (96, 4): 5, (96, 8): 5,
    (110, 1): 4, (110, 2): 5, (110, 3): 3,
    (118, 1): 4, (123, 3): 3,
    (129, 28): 4, (129, 29): 4,
    (162, 36): 3, (162, 38): 3, (162, 31): 4,
    (176, 10): 5, (177, 6): 5, (186, 25): 4,
    (211, 4): 4, (212, 15): 4,
    (230, 35): 4, (230, 45): 4, (230, 49): 4,
}
STATION = re.compile(r"\bV(\d+),?\s*(\d{6})E?\s*,?\s*(\d{6,7})N?\s*Layer\b")
PLAN = re.compile(r"\b(\d{6})\s*(\d{6,7})\s*(V(?:ES)?\d+(?: +& +V\d+)?)")
TAG = re.compile(r"\b(saturated|zone of saturation|likely aquifer|water bearing)\b", re.I)


def check(test, why):
    if not test:
        raise ValueError(why)


def pages(inv, ref):
    from pypdf import PdfReader
    path = CACHE / f"{ref}.pdf"
    entry, = [v for v in inv["planning_sources"] if v["document"] == ref]
    check(hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"],
          f"Document {ref} changed")
    return PdfReader(path).pages


def planned(inv):
    doc = pages(inv, 53)
    entries = []
    for page in sorted({s["pdf_page"] for s in inv["main_report_sequences"]}):
        body = doc[page-1].extract_text()
        check("WGS84 UTM37N" in " ".join(body.split()), "Check coordinate system")
        if page == 62:
            body += "\n" + doc[62].extract_text()
        entries.extend(PLAN.findall(body))
    for group in inv["main_report_sequences"]:
        for rank, code in enumerate(group["ves_in_priority_order"], 1):
            x, y, name = entries.pop(0)
            check(code == " ".join(name.split()), "Planning table order changed")
            yield dict(table=group["table"], sequence=group["sequence"], rank=rank,
                       ves=code), (int(x), int(y))
    check(not entries, "Unreconciled planning rows")


def profiles(inv):
    doc = pages(inv, 131)
    pages_text = [""] + [p.extract_text() for p in doc]
    check("37N, WGS84" in pages_text[7], "Check report coordinate system")
    for number, body in enumerate(pages_text):
        for m in STATION.finditer(body):
            key = number, int(m[1])
            xy = int(m[2]), int(m[3])
            # A few station headers and layer rows straddle pages.
            tail = body[m.end():] + "\n" + pages_text[number+1]
            yield key, xy, re.split(r"Priority|Fig[.]|\*the reduction", tail)[0]


def resistivity(key, text):
    layer = LAYERS[key]
    # Require an explicit single-value column, including split lines at p.67.
    m = re.search(rf"(?m)^\s*{layer}\s+(\d+(?:[.]\d+)?)\*?\s+", text)
    check(m, f"Missing layer {key}")
    rest = text[m.end():]
    check(not re.match(r"[-–]\s*\d", rest), f"Range at {key}")
    words = re.split(rf"(?m)^\s*{layer+1}\s+", rest)[0]
    check(TAG.search(" ".join(words.split())), f"Review interpreted interval {key}")
    return float(m[1])


def extract(inv):
    data = list(profiles(inv))
    rows, skipped = [], Counter()
    seen = set()
    for item, xy in planned(inv):
        if "&" in item["ves"]:
            skipped["paired_station"] += 1
            continue
        hits = [(key, math.dist(xy, pt), desc) for key, pt, desc in data
                if math.dist(xy, pt) <= 50]
        if len(hits) != 1:
            skipped["no_unique_table_within_50m"] += 1
            continue
        key, distance, text = hits[0]
        station = re.fullmatch(r"V(?:ES)?(\d+)", item["ves"])
        check(station, "Unexpected station identifier")
        if key[1] != int(station[1]):
            skipped["station_id_disagrees"] += 1
            continue
        if key == (123, 5):
            check(re.search(r"19\s*-\s*28", text), "Check ranged target")
            skipped["range"] += 1
            continue
        check(key in LAYERS and key not in seen, f"Check extraction {key}")
        seen.add(key)
        rows.append(dict(**item, page=key[0], layer=LAYERS[key], rho=resistivity(key, text),
                         offset_m=round(distance, 3)))
    check(seen == set(LAYERS), "Missing expected profile")
    check(len(rows) + sum(skipped.values()) == inv["recommendation_rows"], "Coverage")
    return rows, dict(skipped)


def compare(inv, rows, radius=50):
    buckets = defaultdict(list)
    for r in rows:
        if r["offset_m"] <= radius:
            buckets[r["table"], r["sequence"]].append(r)
    count = exact = ties = pairs = n = 0
    agreements = 0.0
    for g in inv["main_report_sequences"]:
        group = sorted(buckets[g["table"], g["sequence"]], key=lambda x: x["rank"])
        if len(group) != len(g["ves_in_priority_order"]):
            continue
        n += len(group)
        count += 1
        best = min(v["rho"] for v in group)
        check(sum(v["rho"] == best for v in group) == 1, "Tied first requires review")
        exact += group[0]["rho"] == best
        for a, b in combinations(group, 2):
            pairs += 1
            ties += a["rho"] == b["rho"]
            agreements += (a["rho"] < b["rho"]) + 0.5 * (a["rho"] == b["rho"])
    return dict(complete_lists=count, candidates=n, first_choice_matches=exact,
                pairs=pairs, tied_pairs=ties, agreement_credit=agreements)


def audit():
    inv = inventory()
    rows, skipped = extract(inv)
    return dict(rows=rows, summary=dict(usable_profiles=len(rows), exclusions=skipped,
                                       within_50m=compare(inv, rows), exact=compare(inv, rows, 0)))


if __name__ == "__main__":
    result = audit()
    print(json.dumps(result["summary"],indent=2))
