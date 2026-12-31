"""Custodian-side lock and descriptive comparison. Never infer field readiness.

Inputs are reviewed blinded packages. No code here can verify historical
provenance, independent custody or that the expert did not see the outcomes.
"""
import argparse
import hashlib
import json
import math
import random
import re
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean
from decimal import Decimal

HERE = Path(__file__).resolve().parent
BASE = {"position", "terrain", "conventional", "electrical_model"}
EXTRA = {"expert", "hybrid", "ai"}
RULES = {"ves", "width"}
ENDPOINTS = {"encounter", "flow", "conductivity"}
SOURCES = ("screening", "design", "code", "package")
SITE = """id area choice_set profile campaign survey_date drilling_date decision_date expert_date
depth_limit_m geology_code attempt_cost scores measurement readers_agree""".split()
PACKAGE = """case endpoint setting rule comparator depth_policy source_digest
outcome_digest custody_digest settings_digest training_digest cost budgets sites
threshold pump_hours max_drawdown_m""".split()
LABEL = "id status reached_m strike_m sustained_m3h hours drawdown_m ec25_us_cm".split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def strict(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "Duplicate JSON key")
        out[key] = value
    return out


def load(blob):
    return json.loads(blob, object_pairs_hook=strict)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def number(x, positive=False):
    require(type(x) in (float, int) and math.isfinite(x) and (not positive or x > 0),
            "Expected finite numeric input with valid sign")
    return x


def token(x):
    require(isinstance(x, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", x), "Expected masked ID")
    return x


def ranks(site, rule):
    scores = dict(site["scores"])
    measured = site["measurement"]
    if site["readers_agree"]:
        value = number(measured, True)
        scores[rule] = -value if rule == "ves" else value
    else:
        require(measured is None, "Omit disputed measurement")
        scores[rule] = None
    return scores


def order(rows, method, rule, fallback):
    # Rank interpretable profiles first. Fill any shortfall by locked comparator.
    def key(s):
        value = ranks(s, rule)[method]
        return (value is None, -(s["scores"][fallback] if value is None else value), s["id"])
    return sorted(rows, key=key)


def prefix(rows, budget, fee):
    cash = Decimal(str(budget)) - len(rows) * Decimal(str(fee))
    chosen = []
    for row in rows:
        price = Decimal(str(row["attempt_cost"]))
        if cash < price:
            break
        cash -= price
        chosen.append(row["id"])
    return chosen


def validate(p):
    require(set(p) == set(PACKAGE), "Unexpected or missing package fields")
    require(p["case"] in {"development", "candidate"}, "Invalid status")
    require(p["rule"] in RULES and p["endpoint"] in ENDPOINTS, "Invalid policy")
    require(p["setting"] in {"transfer", "local"}, "Split settings")
    token(p["depth_policy"])
    for k in ("source_digest", "custody_digest", "settings_digest", "training_digest", "outcome_digest"):
        require(re.fullmatch("[a-f0-9]{64}", p[k]), "Need source and custody records")
    for k in ("threshold", "pump_hours", "max_drawdown_m"):
        needed = p["endpoint"] == "flow" or (k == "threshold" and p["endpoint"] == "conductivity")
        if needed:
            number(p[k], True)
        else:
            require(p[k] is None, "Unused threshold")
    require(p["sites"], "No candidates")
    groups, ids, profiles, campaigns = defaultdict(list), set(), set(), {}
    methods = set(p["sites"][0]["scores"])
    require(BASE <= methods <= BASE | EXTRA and p["comparator"] in methods - {"ai", "hybrid"},
            "Missing baseline or invalid comparator")
    for s in p["sites"]:
        require(set(s) == set(SITE), "Extra fields, outcomes or missing predictors")
        for k in ("id", "area", "choice_set", "profile", "campaign", "geology_code"):
            token(s[k])
        require(s["id"] not in ids and s["profile"] not in profiles, "Repeated attempt or profile")
        ids.add(s["id"])
        profiles.add(s["profile"])
        require(campaigns.setdefault(s["campaign"], s["area"]) == s["area"],
                "Shared campaign must stay in one analysis unit")
        survey, decision, drill = [date.fromisoformat(s[k]) for k in
                                   ("survey_date", "decision_date", "drilling_date")]
        require(survey <= decision < drill, "Pre-drilling chronology unverified")
        if "expert" in methods:
            require(date.fromisoformat(s["expert_date"]) <= decision, "Late recommendation")
        else:
            require(s["expert_date"] is None, "Unexpected recommendation date")
        require(set(s["scores"]) == methods, "Inconsistent baseline coverage")
        for v in s["scores"].values():
            number(v)
        require(type(s["readers_agree"]) is bool, "Reader adjudication required")
        ranks(s, p["rule"])
        number(s["depth_limit_m"], True)
        groups[s["choice_set"]].append(s)
        if p["cost"] is not None:
            number(s["attempt_cost"], True)
        else:
            require(s["attempt_cost"] is None, "Missing survey costs")
    if p["cost"] is not None:
        require(set(p["cost"]) == methods | {p["rule"]} and set(p["budgets"]) == set(groups),
                "All costs required")
        for fee in p["cost"].values():
            require(number(fee) >= 0, "Negative cost")
        for b in p["budgets"].values():
            number(b, True)
    else:
        require(p["budgets"] is None, "Cannot use partial costs")
    return groups, sorted(methods | {p["rule"]})


def lock(blob):
    p = load(blob)
    groups, methods = validate(p)
    plans = {}
    for group, rows in sorted(groups.items()):
        require(len({s["area"] for s in rows}) == 1, "Choice set crosses area boundary")
        fixed, budget = {}, {}
        # The entire list must have been rankable at one time.
        require(max(date.fromisoformat(s["decision_date"]) for s in rows) <
                min(date.fromisoformat(s["drilling_date"]) for s in rows), "Later data in earlier decision")
        for name in methods:
            ranking = order(rows, name, p["rule"], p["comparator"])
            if len(rows) >= 4:
                fixed[name] = [s["id"] for s in ranking[:math.ceil(len(rows)/4)]]
            if p["cost"] is not None:
                budget[name] = prefix(ranking, p["budgets"][group], p["cost"][name])
        # Budgets quoted in standard-attempt units, separate within each local choice.
        if budget:
            # One masked lottery for a realised uniform comparator. Also report
            # the exact uniform expectation for the fixed top-quarter diagnostic.
            lottery = sorted(rows, key=lambda x: x["id"])
            random.Random("112027/" + group).shuffle(lottery)
            budget["uniform"] = prefix(lottery, p["budgets"][group], 0)
        plans[group] = {"area": rows[0]["area"], "quota": fixed, "budget": budget}
    files = [HERE/"SCREENING.md", HERE/"DESIGN.md", Path(__file__)]
    digests = dict(zip(SOURCES, [sha(path.read_bytes()) for path in files] + [sha(blob)]))
    return (json.dumps({"sha256": digests, "plans": plans}, sort_keys=True, indent=2) + "\n").encode()


def label(row, s, p):
    require(set(row) == set(LABEL), "Unexpected or absent outcome fields")
    status = row["status"]
    require(status in {"water", "dry", "mechanical", "early", "unknown", "conflict"}, "Status")
    for k in LABEL[2:]:
        if row[k] is not None:
            require(number(row[k]) >= 0, "Negative measurement")
    reached, strike = row["reached_m"], row["strike_m"]
    if status in {"mechanical", "early", "unknown", "conflict"} or not reached:
        return None
    if status == "dry":
        if (p["endpoint"] == "conductivity" or reached < s["depth_limit_m"] or
                strike is not None or row["sustained_m3h"] or row["ec25_us_cm"] is not None):
            return None
        return 0
    if strike is None:
        if not row["sustained_m3h"] or reached > s["depth_limit_m"]:
            return None
    elif strike > min(reached, s["depth_limit_m"]):
        return None
    if p["endpoint"] == "encounter":
        return 1
    if reached > s["depth_limit_m"]:
        return None
    if p["endpoint"] == "conductivity":
        ec = row["ec25_us_cm"]
        return None if ec is None or ec == 0 else int(ec <= p["threshold"])
    if (row["hours"] or 0) < p["pump_hours"] or None in (row["sustained_m3h"], row["drawdown_m"]):
        return None
    return int(row["sustained_m3h"] >= p["threshold"] and row["drawdown_m"] <= p["max_drawdown_m"])


def bounds(left, right, y):
    """Sharp paired bounds in hits. A shared unknown cancels exactly."""
    plus, minus = set(left) - set(right), set(right) - set(left)
    delta = sum(y[k] or 0 for k in plus) - sum(y[k] or 0 for k in minus)
    return [delta - sum(y[k] is None for k in minus), delta + sum(y[k] is None for k in plus)]


def score(blob, expected, outcomes_path):
    plans = lock(blob)
    require(sha(plans) == expected, "Lock differs from external receipt")
    p, areas = load(blob), load(plans)["plans"]
    require(any(a["budget"] or a["quota"] for a in areas.values()),
            "No eligible comparison. Keep outcomes sealed")
    data = outcomes_path.read_bytes()
    require(sha(data) == p["outcome_digest"], "Custodian outcome file changed")
    rows = load(data)
    truth = {r["id"]: r for r in rows}
    require(len(rows) == len(truth) and set(truth) == {s["id"] for s in p["sites"]},
            "Every attempt requires exactly one record, including unresolved attempts")
    y = {s["id"]: label(truth[s["id"]], s, p) for s in p["sites"]}
    results = {}
    for kind in ("quota", "budget"):
        details = []
        by_area = defaultdict(list)
        for group, tasks in areas.items():
            if tasks[kind]:
                by_area[tasks["area"]].append(group)
        for area, groups in by_area.items():
            # Pool counts and allocated budgets inside each connected area,
            # preserving each community's independent order and spending cap.
            task = defaultdict(list)
            for group in groups:
                for name, picks in areas[group][kind].items():
                    task[name].extend(picks)
            denom = (sum(p["budgets"][g] for g in groups) if kind == "budget"
                     else len(task[p["rule"]]))
            line = {}
            for name, picks in task.items():
                lo, hi = bounds(picks, task[p["comparator"]], y)
                line[name] = {"slots": len(picks), "hits": sum(y[i] == 1 for i in picks),
                              "unknown": sum(y[i] is None for i in picks),
                              "difference_per_100": [100*lo/denom, 100*hi/denom]}
            if kind == "quota":
                uniform = {"slots": denom, "hits": 0.0, "unknown": 0.0}
                for g in groups:
                    ids = [s["id"] for s in p["sites"] if s["choice_set"] == g]
                    frac = len(areas[g][kind][p["rule"]]) / len(ids)
                    uniform["hits"] += frac * sum(y[k] == 1 for k in ids)
                    uniform["unknown"] += frac * sum(y[k] is None for k in ids)
                line["uniform_expected"] = uniform
            details.append(line)
        if details:
            names = [name for name in details[0] if name != "uniform_expected"]
            results[kind] = {"areas": len(details), "details": details,
                             "area_mean_difference_per_100": {
                                 name: [mean(a[name]["difference_per_100"][i] for a in details)
                                        for i in range(2)] for name in names}}
    return {"case": p["case"], "setting": p["setting"], "endpoint": p["endpoint"],
            "rule": p["rule"], "comparator": p["comparator"], "attempts": len(y),
            "choice_sets": len(areas), "areas_total": len({v["area"] for v in areas.values()}), "unresolved": list(y.values()).count(None),
            "abstentions": sum(not s["readers_agree"] for s in p["sites"]),
            "expert_available": "expert" in p["sites"][0]["scores"],
            "receipt": expected, "descriptive_only": True, "comparisons": results}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("predictors", type=Path)
    sub = cli.add_subparsers(dest="action", required=True)
    sub.add_parser("lock").add_argument("destination", type=Path)
    reveal = sub.add_parser("score")
    reveal.add_argument("outcomes", type=Path)
    reveal.add_argument("receipt")
    args = cli.parse_args()
    raw = args.predictors.read_bytes()
    if args.action == "lock":
        frozen = lock(raw)
        with args.destination.open("xb") as file:
            file.write(frozen)
        print(sha(frozen))
    else:
        print(json.dumps(score(raw, args.receipt, args.outcomes), indent=2))
