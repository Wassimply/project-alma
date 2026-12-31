"""Private, outcome-free screening of survey / attempt links before ranking.

The archive custodian computes distances, checks version history and supplies
a complete candidate graph. Only aggregate accounting is returned by the CLI.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
import json
from pathlib import Path

from research.study11.benchmark import load, number, require, sha, token


def index(records, fields):
    rows = {}
    for r in records:
        require(set(r) == set(fields.split()), "Unexpected fields in masked roster")
        key = token(r["id"])
        require(key not in rows, "Duplicate ID")
        rows[key] = r
    return rows


def match(package, radius=50, exact_only=False):
    """Use only the original signed linkage or a unique reciprocal match."""
    require(radius in (25, 50, 100), "Predefined matching sensitivities only")
    require(set(package) == {"attempts","surveys","links","complete_through_m"},
            "Unexpected fields in matching package")
    require(number(package["complete_through_m"]) >= 100, "Incomplete competition radius")
    attempts = index(package["attempts"], "id start signed_station")
    surveys = index(package["surveys"], "id measured archived calibrated_on_target")
    for s in surveys.values():
        require(type(s["calibrated_on_target"]) is bool, "Unknown calibration")
        if s["measured"] and s["archived"]:
            require(date.fromisoformat(s["measured"]) <= date.fromisoformat(s["archived"]),
                    "Acquisition after archive date")
    edges, choices, reverse = {}, defaultdict(set), defaultdict(set)
    for link in package["links"]:
        require(set(link) == {"attempt","station","distance_m"}, "Unexpected link fields")
        i, j, d = link["attempt"], link["station"], number(link["distance_m"])
        require(i in attempts and j in surveys and d >= 0, "Invalid link")
        require((i,j) not in edges, "Duplicate edge")
        edges[i,j] = d
        if d <= 100:
            choices[i].add(j)
            reverse[j].add(i)
    signed = Counter(r["signed_station"] for r in attempts.values() if r["signed_station"])
    held, kept = {}, {}
    for i, a in attempts.items():
        j = a["signed_station"]
        if j is not None:
            token(j)
            if j not in surveys or (i,j) not in edges:
                held[i] = "unverified_identifier"
                continue
            if signed[j] != 1:
                held[i] = "repeated_identifier"
                continue
            if edges[i,j] > 100 or any(edges[i,x] < edges[i,j] for x in choices[i]):
                held[i] = "identifier_location_conflict"
                continue
        else:
            if exact_only or not choices[i]:
                held[i] = "no_candidate"
                continue
            if len(choices[i]) > 1:
                held[i] = "competing_stations"
                continue
            j = next(iter(choices[i]))
            if len(reverse[j]) != 1 or j in signed:
                held[i] = "competing_attempts"
                continue
            if edges[i,j] > radius:
                held[i] = "outside_radius"
                continue
        s = surveys[j]
        if s["calibrated_on_target"]:
            held[i] = "target_informed"
        elif not all([a["start"],s["measured"],s["archived"]]):
            held[i] = "missing_chronology"
        elif date.fromisoformat(s["archived"]) >= date.fromisoformat(a["start"]):
            held[i] = "late_archive"
        else:
            kept[i] = j
    require(len(kept) == len(set(kept.values())), "Reused profile")
    return kept, held


def review(blob):
    package = load(blob)
    summary = {"input_digest":sha(blob), "attempts":len(package["attempts"]),
               "surveys":len(package["surveys"]), "decisions":{}}
    for key, limit, exact in [("primary",50,False),("signed_only",50,True),
                              ("tight",25,False),("wide",100,False)]:
        linked, held = match(package, limit, exact)
        summary["decisions"][key] = {
            "pending_review":len(linked), "held":dict(Counter(held.values())),
            "private_link_digest":sha(json.dumps(linked, sort_keys=True).encode())}
    return summary


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("roster", type=Path)
    print(json.dumps(review(cli.parse_args().roster.read_bytes()), indent=2))
