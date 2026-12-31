"""Blinding, fixed-budget selection and archival evidence regression checks."""
import json
import tempfile
import unittest
from pathlib import Path

from research.study11 import benchmark as b, catalogue, ethiopia
from research.study11.example import example, encode

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/groundwater/study11"


class LockTests(unittest.TestCase):
    def setUp(self):
        self.p, self.sealed = example()
        self.rows = json.loads(self.sealed)
        self.s = self.p["sites"][0]
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "labels"
        self.path.write_bytes(self.sealed)

    def test_blind_integrity_and_costs(self):
        data = encode(self.p)
        receipt = b.sha(b.lock(data))
        result = b.score(data, receipt, self.path)
        self.assertEqual(result["receipt"], receipt)
        self.assertEqual(result["unresolved"], 2)
        self.assertEqual(result["abstentions"], 1)
        self.assertEqual(result["comparisons"]["quota"]["details"][0]["ves"]["hits"], 1)
        self.assertEqual(result["comparisons"]["budget"]["details"][0]["ves"]["slots"], 2)
        # Changing a fee, threshold or prediction invalidates the lock before reading any label.
        self.p["cost"]["ves"] = 0.06
        with self.assertRaisesRegex(ValueError, "external receipt"):
            b.score(encode(self.p), receipt, self.path.with_name("absent"))
        self.assertEqual(len(json.loads(b.lock(encode(self.p)))["plans"]["regionA"]["budget"]["ves"]), 1)
        self.path.write_bytes(self.sealed + b" ")
        with self.assertRaisesRegex(ValueError, "outcome file changed"):
            b.score(data, receipt, self.path)

    def test_reject_leakage_and_ambiguous_units(self):
        for update in ({"yield": 5}, {"expert_date":"2020-09-10"}, {"survey_date":"2020-08-03"},
                       {"drilling_date":"2020-06-10"}, {"profile":"pr4"}, {"id":"r4"},
                       {"area":"other"}, {"readers_agree":False}, {"measurement":0},
                       {"attempt_cost":-1}, {"scores":{"terrain":1, "post_drill":0}}):
            p, _ = example()
            p["sites"][0].update(update)
            with self.assertRaises(ValueError, msg=str(update)):
                b.lock(encode(p))
        with self.assertRaises(ValueError):
            b.load('{"area":"a","area":"b"}')

    def test_no_invented_outcomes(self):
        for update in (dict(status="dry", reached_m=77), dict(status="dry", strike_m=77),
                       dict(status="mechanical"), dict(status="water", sustained_m3h=0),
                       dict(status="water", strike_m=81), dict(status="conflict")):
            self.assertIsNone(b.label({**self.rows[1], **update}, self.s, self.p))
        self.assertEqual(b.bounds(["a","b"], ["b","c"], dict(a=1, b=None, c=None)), [0,1])
        self.assertEqual(b.bounds(["a"], ["a"], dict(a=None)), [0,0])

    def test_screening_is_independent_of_flow(self):
        p = dict(self.p, endpoint="flow", threshold=2, pump_hours=24, max_drawdown_m=10)
        self.assertEqual(b.label(self.rows[0], self.s, p), 1)
        self.assertEqual(b.label(self.rows[1], self.s, p), 0)
        self.assertIsNone(b.label({**self.rows[0], "hours":1}, self.s, p))
        p.update(endpoint="conductivity", threshold=1000, pump_hours=None, max_drawdown_m=None)
        self.assertEqual(b.label(self.rows[0], self.s, p), 0)
        self.assertIsNone(b.label(self.rows[1], self.s, p))
        self.assertIsNone(b.label({**self.rows[0], "ec25_us_cm":None}, self.s, p))

    def test_no_expert_or_real_costs(self):
        self.p.update(cost=None, budgets=None, comparator="conventional")
        for s in self.p["sites"]:
            del s["scores"]["expert"]
            s.update(attempt_cost=None, expert_date=None)
        data = encode(self.p)
        out = b.score(data, b.sha(b.lock(data)), self.path)
        self.assertFalse(out["expert_available"])
        self.assertNotIn("budget", out["comparisons"])
        self.assertTrue(out["descriptive_only"])

    def test_distinct_local_choices_stay_in_one_area(self):
        for i, site in enumerate(self.p["sites"]):
            site["choice_set"] = str(i // 2)
        self.p["budgets"] = {"0":1.1, "1":1.1}
        data = encode(self.p)
        out = b.score(data, b.sha(b.lock(data)), self.path)
        self.assertEqual(out["areas_total"], 1)
        self.assertEqual(out["choice_sets"], 2)
        self.assertEqual(out["comparisons"]["budget"]["areas"], 1)
        self.assertEqual(out["comparisons"]["budget"]["details"][0]["expert"]["slots"], 2)
        self.assertNotIn("quota", out["comparisons"])

    def test_small_lists_do_not_unlock_outcomes_without_costs(self):
        for i, site in enumerate(self.p["sites"]):
            site.update(choice_set=str(i // 2), attempt_cost=None)
        self.p.update(cost=None, budgets=None)
        data = encode(self.p)
        with self.assertRaisesRegex(ValueError, "Keep outcomes sealed"):
            b.score(data, b.sha(b.lock(data)), self.path.with_name("absent"))

    def test_exact_outcome_roster(self):
        for bad in [self.rows[:-1], self.rows + [self.rows[0]]]:
            raw = encode(bad)
            self.p["outcome_digest"] = b.sha(raw)
            self.path.write_bytes(raw)
            data = encode(self.p)
            with self.assertRaisesRegex(ValueError, "exactly one"):
                b.score(data, b.sha(b.lock(data)), self.path)


class EvidenceTests(unittest.TestCase):
    def test_source_search_and_triage(self):
        d = json.loads(catalogue.RESULT.read_bytes())
        self.assertEqual([(r["key"], r["query"], r["url"]) for r in d["queries"]], list(catalogue.urls()))
        self.assertEqual(catalogue.counts(d), dict(queries_ok=28, rows=464, identifiers=361,
                                                   paired_terms=139, priority=36, failure_terms=13))
        expected = {r["id"] for r in d["records"] if {"well", "electrical"} <= set(r["flags"])
                    and set(r["flags"]) & {"failure", "siting", "flow"}}
        decisions = json.loads((OUT/"triage.json").read_bytes())
        ids = [k for x in decisions for k in x["records"]]
        self.assertEqual(len(ids), len(expected))
        self.assertEqual(set(ids), expected)

    def test_planning_inventory(self):
        sizes = [n for row in ethiopia.TABLES for n in row[-1]]
        self.assertEqual(sorted(sizes), [2]+16*[3])
        self.assertEqual(sum(sizes),50)
        self.assertEqual(set(ethiopia.PLANS),{53,131,139})

    def test_rehearsal_matches_earlier_quota(self):
        cases = json.loads((OUT/"rehearsal.json").read_bytes())
        prior = json.loads((OUT.parent/"study09/tanzania.json").read_bytes())
        self.assertEqual(cases["source_lock"], prior["prediction_lock_sha256"])
        x = prior["comparisons"]["within_100m_encounter"]["combined_minus_hits"]["terrain"]
        self.assertEqual(cases["scenarios"][0]["incremental_encounters"], x)
        self.assertEqual(cases["scenarios"][0]["terrain_slots"], 3)
        self.assertEqual(len(cases["scenarios"]), 14)

    def test_study06_denominators(self):
        sets = json.loads((OUT.parent/"arid/sealed.json").read_bytes())["sets"]
        page = (ROOT/"docs/study-06.html").read_text()
        for key in ["drylands", "arid (index under 0.2)", "semi-arid (0.2 to 0.5)",
                    "all sealed wells", "drylands, drilled 2019 or later"]:
            self.assertIn(format(sets[key]["wells_in_scored_squares"], ","), page)


class SurveyMatchTests(unittest.TestCase):
    def setUp(self):
        self.p = dict(complete_through_m=100, attempts=[
            dict(id="a", start="2022-01-02", signed_station="k"),
            dict(id="b", start="2022-01-03", signed_station=None)],
            surveys=[dict(id=k, measured="2021-08-03", archived="2021-09-10",
                          calibrated_on_target=False) for k in ("j", "k")],
            links=[dict(attempt="a",station="k",distance_m=3),
                   dict(attempt="b",station="j",distance_m=42)])

    def test_radius_and_competing_neighbors(self):
        from research.study11.linkage import review, match
        audit = review(encode(self.p))["decisions"]
        self.assertEqual([x["pending_review"] for x in audit.values()], [2,1,1,2])
        self.p["links"].append(dict(attempt="b",station="k",distance_m=90))
        self.assertEqual(match(self.p)[1], {"b":"competing_stations"})
        self.p["links"][-1].update(attempt="a",station="j")
        self.assertEqual(match(self.p)[1], {"b":"competing_attempts"})

    def test_chronology_and_reuse(self):
        from research.study11.linkage import match
        self.p["surveys"][0]["archived"] = "2022-01-03"
        self.p["surveys"][1]["calibrated_on_target"] = True
        self.assertEqual(match(self.p)[1], {"b":"late_archive","a":"target_informed"})
        self.p["attempts"][1]["signed_station"] = "k"
        self.assertFalse(match(self.p)[0])
        self.p["attempts"][1]["result"] = "dry"
        with self.assertRaises(ValueError):
            match(self.p)

    def test_ethiopia_choice_sets(self):
        from math import comb
        design_run = json.loads((OUT/"feasibility.json").read_text())
        sizes = [n for row in ethiopia.TABLES for n in row[-1]]
        pairs = [sum(comb(min(n,k),2) for n in sizes) for k in (1,2,3)]
        self.assertEqual(design_run["sets_eligible_for_four_candidate_diagnostic"], 0)
        self.assertEqual([s["within_list_pairs_before_ties"]
                          for s in design_run["ascertainment_scenarios"]], pairs)
        self.assertEqual(pairs,[0,17,49])
