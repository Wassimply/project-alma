"""Reproduce the GW4E retrospective implementation and encounter audit.

Run with Python 3.12 and pypdf 7.4.2 with authorized local copies of
the three planning and fourteen completion documents. The evidence ledger
is a manual abstraction with page and text checks, not an automated reader.
Location matching uses the planning inventory and positions only.
"""
import json
import re
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from io import BytesIO
from math import dist

from . import electrical, planning
from .benchmark import bounds
from .ethiopia import require
from .ethiopia import CACHE

OUT = CACHE.parents[3] / "results/groundwater/study11"
# Manual PDF page selectors. Document, programme stratum, position pages,
# datum page when documented, drilling start page and date, evidence page.
# All station details stay in memory. Emit aggregate counts only.
REVIEW = {
    163: (2,4,34,4,7,"14/04/2023","2023-04-14",7),
    164: (2,5,29,29,7,"27/06/2021","2021-06-27",20),
    165: (3,5,6,None,6,"March 12, 2021","2021-03-12",22),
    166: (3,5,7,5,7,"January 17, 2022","2022-01-17",21),
    167: (4,7,5,5,7,"10/10/21","2021-10-10",18),
    168: (4,4,5,4,4,"16/01/2021","2021-01-16",5),
    169: (5,5,6,None,6,"23/09/2022","2022-09-23",8),
    170: (5,4,5,4,5,"14 May, 2022","2022-05-14",11),
    171: (6,5,6,5,6,"Jan. 21,2022","2022-01-21",9),
    172: (6,5,6,5,6,"17/11/2021","2021-11-17",7),
    173: (7,5,6,26,6,"March 26, 2022","2022-03-26",6),
    174: (7,5,6,27,6,"12/01/2022","2022-01-12",6),
    175: (8,7,5,5,7,"3rd of June 2021","2021-06-03",7),
    176: (8,5,6,5,6,"11th of July,2021","2021-07-11",6),
}
POSITION = re.compile(r"(?<!\d)(0?\d{6})(?:[.]\d+)?(?!\d).{1,24}?(?<!\d)(\d{6,7})(?!\d)")
VERSIONS = ("main", "field")


def positions(text):
    return [tuple(map(int, m.groups())) for m in POSITION.finditer(text)]


def read_reports():
    from pypdf import PdfReader

    hashes = json.loads((OUT/"sources.json").read_text())
    attempts, evidence = {}, {}
    for i, (cluster,p,q,w,s,token,start,e) in REVIEW.items():
        raw = (CACHE/f"{i}.pdf").read_bytes()
        require(sha256(raw).hexdigest() == hashes[str(i)], f"Changed document {i}")
        reader = PdfReader(BytesIO(raw))
        pages = {j: " ".join(reader.pages[j-1].extract_text().split())
                 for j in {p,q,w,s,e,5,6,9} if j}
        require(token in pages[s] and date.fromisoformat(start) > date(2020,9,1), f"Date {i}")
        if "no water was encountered" in pages[e]:
            require("final depth of 408 m" in pages[e], "Check dry depth")
            observation = "dry_at_depth"
        elif "45m against the plan" in pages[e]:
            require("Not intercepted" in pages[6], "Stop status")
            observation = "early_stop"
        else:
            # One selected page is a numerical pumping table with units in the header.
            require(re.search(r"\b[1-9]\d*(?:\.\d+)?\s*l(?:/s|ps)", pages[e], re.I)
                    or (e == 22 and re.search(r"\b\d+\.\d+ \d+\.\d+ \d+\.\d+ \d+\.\d+", pages[e])),
                    f"Review pumping evidence {i}")
            observation = "pumping"
        if w:
            require(re.search("WGS[ -]*84", pages[w], re.I), f"Datum {i}")
        a,b = positions(pages[p])[0],positions(pages[q])[0]
        attempts[i] = dict(start=start, cluster=cluster, xy=a, check=b, datum=bool(w))
        if i == 167:
            require("first borehole" in pages[5] and "abandoned" in pages[5], "Prior hole")
        if i == 175:
            # One additional row with a recorded drilled depth. Competes in
            # reverse matching, never an extra full completion record.
            require("104 GW4E-SN-05" in pages[9], "Additional hole")
            extra = positions(pages[9])
            require(len(extra) == 2 and a == extra[0], "Drilling table")
            attempts["extra"] = dict(cluster=cluster, xy=extra[1], check=None, datum=True)
        evidence[i] = dict(observation=observation)
    require(set(evidence) == set(REVIEW), "Missing reports")
    return attempts, evidence


def key(r):
    return r["table"], r["sequence"], r["ves"]


def position(r):
    return r["easting"], r["northing"]


def link(attempts, rows, radius=50, datum=True):
    """Apply reciprocal competition even to inconsistent secondary positions."""
    kept = {}
    for i, a in attempts.items():
        if a["xy"] != a["check"] or (datum and not a["datum"]):
            continue
        near = [r for r in rows if r["cluster"] == a["cluster"]
                and dist(position(r), a["xy"]) <= 100]
        if len(near) != 1:
            continue
        r = near[0]
        limit = r["tolerance_m"] if radius == "local" else radius
        if dist(position(r), a["xy"]) > limit:
            continue
        if any(dist(pt,position(r)) <= 100 for j,b in attempts.items()
               if i != j and b["cluster"] == a["cluster"]
               for pt in (b["xy"], b["check"]) if pt):
            continue
        kept[i] = r
    return kept


def compare(records, sizes, rho):
    """Only rank implementations with a common identity and membership."""
    n = len(records)
    return dict(lists=n, list_sizes=[sizes[k[:2]] for k in records],
                main_first=sum(v["main"] == 1 for v in records.values()),
                field_first=sum(v["field"] == 1 for v in records.values()),
                electrical_first=(sum(rho[k[:2]] == k for k in records)
                                  if all(k[:2] in rho for k in records) else None),
                uniform_expected=round(sum(1/sizes[k[:2]] for k in records), 6))


def score(plans, attempts, links, electrical_rows, evidence):
    sizes = Counter(key(r)[:2] for r in plans["main"])
    require({key(r) for r in plans["main"]} == {key(r) for r in plans["field"]},
            "Unequal membership")
    rho = defaultdict(dict)
    for r in electrical_rows:
        if r["offset_m"] <= 50:
            rho[key(r)[:2]][key(r)] = r["rho"]
    choices = {g:min(x, key=x.get) for g,x in rho.items() if len(x) == sizes[g]}
    require(all(list(rho[g].values()).count(rho[g][k]) == 1 for g,k in choices.items()),
            "Tied electrical minimum")
    by_version = {}
    chosen = {}
    for version, rows in links.items():
        groups = defaultdict(list)
        for i,r in rows.items():
            groups[key(r)[:2]].append(i)
        single = [v[0] for v in groups.values() if len(v) == 1]
        earliest = [min(v,key=lambda i: attempts[i]["start"]) for v in groups.values()]
        chosen[version] = (set(single),set(earliest))
        by_version[version] = dict(attempts=len(rows), single=len(single),
            single_first=sum(rows[i]["rank"] == 1 for i in single),
            single_sizes=[sizes[key(rows[i])[:2]] for i in sorted(single)],
            uniform_expected=round(sum(1/sizes[key(rows[i])[:2]] for i in single),6),
            multiple=len(groups)-len(single), earliest=len(earliest),
            earliest_first=sum(rows[i]["rank"] == 1 for i in earliest))
    m,f = links["main"],links["field"]
    shared = {i for i in m.keys() & f.keys() if key(m[i]) == key(f[i])}

    def common(which):
        return {key(m[i]):dict(main=m[i]["rank"], field=f[i]["rank"])
                for i in sorted(shared & chosen["main"][which] & chosen["field"][which])}

    single = common(0)
    comparable = {k:v for k,v in single.items() if k[:2] in choices}
    # Exploratory partial identification for encounters at the depths attained.
    # Shared unknowns cancel. Never treat a missing alternative as dry.
    y = {key(r):None for r in plans["main"]}
    labels = {"pumping":1, "dry_at_depth":0, "early_stop":None}
    for i in shared:
        y[key(m[i])] = labels[evidence[i]["observation"]]

    def limits(gset):
        left = [choices[g] for g in gset]
        right = [key(r) for r in plans["main"] if r["rank"] == 1 and key(r)[:2] in gset]
        return dict(lists=len(left), known_main_water=sum(y[k] == 1 for k in right),
                    known_electrical_water=sum(y[k] == 1 for k in left),
                    electrical_minus_main=bounds(left,right,y))

    groups = defaultdict(set)
    for i in shared:
        groups[key(m[i])[:2]].add(y[key(m[i])])
    return dict(by_version=by_version, same_station=len(shared),
                common_single=compare(single,sizes,choices),
                common_earliest=compare(common(1),sizes,choices),
                common_electrical=compare(comparable,sizes,choices),
                matched_bounds=limits({k[:2] for k in comparable}),
                full_bounds=limits(set(choices)),
                resolved_water_dry_lists=sum({0,1} <= v for v in groups.values()))


def run():
    plans = planning.extract()
    layers = electrical.audit()
    attempts, evidence = read_reports()
    scenarios = {}
    for mode in ("documented_datum", "assumed_grid"):
        datum = mode == "documented_datum"
        sensitivity = {}
        for radius in (25,50,100,"local"):
            links = {v:link(attempts, plans[v], radius, datum) for v in VERSIONS}
            union = links["main"].keys() | links["field"].keys()
            sensitivity[str(radius)] = dict(main=len(links["main"]), field=len(links["field"]),
                                            either=len(union))
            if radius == 50:
                benchmark = score(plans, attempts, links, layers["rows"], evidence)
        scenarios[mode] = dict(sensitivity=sensitivity, **benchmark)
    return dict(scope="GW4E retrospective audit, development only. No encounter-rate validation.",
                planning=planning.summary(plans), electrical=layers["summary"],
                primary=len(evidence), observations=dict(Counter(r["observation"] for r in evidence.values())),
                scenarios=scenarios,
                independent_benchmark=dict(eligible=False,
                    reasons=["No signed operational order or complete register",
                             "No matched shortlist with both confirmed water and dry outcomes",
                             "No comparable cost, depth, flow and conductivity protocols",
                             "Opened development records excluded from independent evaluation"]))


if __name__ == "__main__":
    result = run()
    require(result == json.loads((OUT/"benchmark.json").read_text()), "Aggregate result changed")
    print(json.dumps(result, indent=2))
