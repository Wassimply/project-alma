"""Public checks use just the aggregates. Numerical checks need the research environment."""
import hashlib
import json
import unittest
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research/study09"
REPORT = ROOT / "results/groundwater/study09/tanzania.json"
RESULT = json.loads(REPORT.read_text())


class TanzaniaReport(unittest.TestCase):
    def test_lock_and_inputs(self):
        audit = RESULT["audit"]
        self.assertEqual(audit["protocol_sha256"], hashlib.sha256(
            (HERE / "tanzania_protocol.md").read_bytes()).hexdigest())
        self.assertEqual(RESULT["implementation_sha256"], hashlib.sha256(
            (HERE / "tanzania.py").read_bytes()).hexdigest())
        self.assertIn(RESULT["prediction_lock_sha256"], (HERE / "tanzania.py").read_text())
        self.assertEqual(audit["drilling_attempts"], audit["matched"] + sum(audit["excluded"].values()))
        self.assertEqual(audit["matched"], 16)
        self.assertEqual(audit["exact_coordinates"], 12)
        self.assertLessEqual(audit["max_offset_m"], 100)
        self.assertGreater(audit["min_lead_days"], 0)
        self.assertEqual(len(audit["sources"]["terrain"]["compressed_tile_sha256"]), 12)
        for document in ("ch5", "ch6", "db6"):
            self.assertRegex(audit["sources"][document]["sha256"], r"^[a-f0-9]{64}$")

    def test_labels_and_leakage(self):
        lab = RESULT["labels"]
        self.assertEqual((lab["confirmed_water"], lab["explicit_no_groundwater"],
                          lab["unresolved"]), (9, 3, 4))
        self.assertEqual(lab["regions_with_confirmed_dry"], 1)
        self.assertEqual(lab["positive_level"], 11)
        self.assertEqual(lab["critical_yield_available"], 9)
        self.assertNotRegex(REPORT.read_text(), r'TD-\d|T-\d+-\d+|"(xy|lat|lon|indices|station|layers)"')

    def test_quotas_and_cost_gate(self):
        for comp in RESULT["comparisons"].values():
            self.assertEqual(comp["selected"], sum((n + 3) // 4 for n in comp["shortlist_group_sizes"]))
            for m in comp["methods"].values():
                lo, hi = m["expected_hit_bounds"]
                self.assertTrue(0 <= lo <= hi <= comp["selected"])
        primary = RESULT["comparisons"]["within_100m_encounter"]
        self.assertEqual(primary["selected"], 3)
        self.assertEqual(primary["combined_minus_hits"]["terrain"], [0, 0])
        self.assertEqual(primary["single_class_training_folds"], 1)
        self.assertEqual(primary["mixed_label_groups_for_auc"], 1)
        self.assertEqual(RESULT["comparisons"]["chronological_encounter"]["single_class_training_folds"], 1)
        self.assertIn("No field advancement", RESULT["decision"])


@unittest.skipUnless(find_spec("numpy") and find_spec("sklearn"), "optional research dependencies")
class TanzaniaNumerics(unittest.TestCase):
    def test_layers(self):
        from research.study09.tanzania import profile
        self.assertEqual(profile([10, 15, 100]), [1.5] + [2.] * 8)
        with self.assertRaises(ValueError):
            profile([12, 4, 18, 2, 27])

    def test_bounds_cancel_shared_unknowns(self):
        from research.study09.tanzania import bounds, picks
        left, right = picks([9, 8, 7, 6, 7]), picks([9, 7, 8, 6, 7])
        self.assertEqual(bounds(left - right, [None, 1, None, 0, 1]), [0., 1.])
        self.assertEqual(picks([0, 0, 0, 0]).tolist(), [0.25] * 4)

    def test_holdout_labels_do_not_change_own_predictions(self):
        from research.study09.tanzania import predict
        rows = [dict(xy=(i, 0), date="20070101" if i < 2 else "20060201",
                     area="A" if i < 2 else "B", terrain=[i]*5, ves=[i]*9, level=i % 2)
                for i in range(5)]
        before = predict(rows, "level", True)[0]
        rows[0]["level"] = 1
        rows[1]["level"] = 0
        self.assertEqual(before, predict(rows, "level", True)[0])
        self.assertEqual(before, predict(rows, "level")[0])
        self.assertEqual(before["train"], 3)
