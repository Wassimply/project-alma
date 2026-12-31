"""Bounded global discovery search. No dataset payloads, individual labels or API key."""
import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/study11/catalogue"
RESULT = ROOT / "results/groundwater/study11/catalogue.json"
QUERIES = {
    "openalex": [
        "electrical resistivity borehole", "borehole yield geophysical survey",
        "vertical electrical sounding groundwater drilling", "groundwater dry boreholes",
        "borehole siting geophysics", "electromagnetic groundwater well yield",
        "forages prospection géophysique", "poços resistividade vazão",
        "groundwater prospecting unsuccessful wells", "electrical resistivity well salinity",
        "groundwater borehole failure", "geoelectrical groundwater exploitation",
        "borehole drilling database groundwater Africa", "geophysical water well productivity",
    ],
    "datacite": [
        '"vertical electrical sounding"', '"borehole yield" AND resistivity',
        '"dry boreholes"', '"borehole siting"', '"electrical profiling" AND groundwater',
        '"borehole drilling" AND geophysics', '"failed boreholes"', '"dry wells" AND groundwater',
        '"sondages électriques" AND forage', '"water well" AND "resistivity" AND "drilling"',
        '"well siting" AND groundwater', '"vertical electrical soundings"',
        '"borehole" AND "groundwater prospectivity"', '"borehole" AND "electrical sounding"',
    ],
}
FLAGS = {
    "electrical": r"resistiv|electri|electromag|geophys|géophys|geof[ií]s|\b(ert|ves|aem|tem|em34|sev|tdem)\b",
    "well": r"bore.?hole|well\b|wells\b|forage|drill|po[çz]o|perfora",
    "flow": r"yield|discharge|flow rate|pump test|pumping test|d[eé]bit|vaz[aã]o",
    "failure": r"\bdry\b|unsuccess|failure|failed|negative|non.?product|unproduct|n[eé]gatif|infructueux|seco",
    "chemistry": r"salinit|conductivit|water quality|\btds\b|min[eé]ralis",
    "siting": r"siting|recommend|pre.?drill|implantation|prospect|target selection",
}


def urls():
    for source, terms in QUERIES.items():
        for i, term in enumerate(terms):
            q = quote(term, safe="")
            if source == "openalex":
                url = ("https://api.openalex.org/works?search=" + q +
                       "&filter=type:dataset&per_page=100&select=id,doi,title,abstract_inverted_index")
            else:
                url = ("https://api.datacite.org/dois?query=" + q +
                       "&resource-type-id=dataset&page%5Bsize%5D=100")
            yield f"{source}{i:02}", term, url


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def read(job):
    key, term, url = job
    path = CACHE / (key + "-" + sha(url.encode())[:10] + ".json")
    if not path.exists():
        try:
            blob = subprocess.check_output(["curl", "-fsSL", "--max-time", "65", url])
            obj = json.loads(blob)
            assert "data" in obj or "results" in obj
            path.write_bytes(blob)
        except (ValueError, AssertionError, subprocess.CalledProcessError):
            return {"key": key, "query": term, "url": url, "status": "unavailable"}, []
    blob = path.read_bytes()
    obj = json.loads(blob)
    records = []
    for row in obj.get("results", obj.get("data", [])):
        if key.startswith("datacite"):
            a = row["attributes"]
            label = (a["titles"] or [{}])[0].get("title", "")
            abstract = " ".join(x.get("description") or "" for x in a.get("descriptions", []))
            ident = row["id"]
        else:
            label = row.get("title") or ""
            abstract = " ".join(row.get("abstract_inverted_index") or {})
            ident = row.get("doi") or row["id"]
        ident = ident.lower().removeprefix("https://doi.org/") if '10.' in ident else ident
        flags = [k for k, rx in FLAGS.items() if re.search(rx, label + " " + abstract, re.I)]
        records.append((ident, label, flags))
    return {"key": key, "query": term, "url": url, "status": "retrieved",
            "accessed": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).date().isoformat(),
            "sha256": sha(blob), "returned": len(records)}, records


def collect(output):
    CACHE.mkdir(exist_ok=True, parents=True)
    records, titles, calls = {}, {}, []
    with ThreadPoolExecutor(max_workers=3) as pool:
        for call, rows in pool.map(read, urls()):
            calls.append(call)
            for ident, label, flags in rows:
                titles[ident] = label
                x = records.setdefault(ident, {"id": ident, "via": [], "flags": []})
                x["via"].append(call["key"])
                x["flags"] = sorted(set(x["flags"] + flags))
    output.parent.mkdir(exist_ok=True, parents=True)
    data = {"queries": calls, "records": sorted(records.values(), key=lambda x: x["id"])}
    output.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    (CACHE / "titles.json").write_text(json.dumps(titles, ensure_ascii=False))
    return data


def counts(data):
    flags = Counter()
    for r in data["records"]:
        f = set(r["flags"])
        if {"electrical", "well"} <= f:
            flags["paired_terms"] += 1
            if f & {"flow", "failure", "siting"}:
                flags["priority"] += 1
            if "failure" in f:
                flags["failure_terms"] += 1
    return {"queries_ok": sum(c["status"] == "retrieved" for c in data["queries"]),
            "rows": sum(c.get("returned", 0) for c in data["queries"]),
            "identifiers": len(data["records"]), **flags}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--collect", type=Path, help="Query catalogues into a new snapshot file")
    args = cli.parse_args()
    if args.collect and args.collect.exists():
        cli.error("Use a new snapshot filename")
    data = collect(args.collect) if args.collect else json.loads(RESULT.read_bytes())
    print(json.dumps(counts(data)))
