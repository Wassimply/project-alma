"""The aggregate Study 09A salinity audit requires no network or private archives."""

import hashlib
import json
import unittest
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research/study09"
OUT = ROOT / "results/groundwater/study09"
BASE = json.loads((OUT / "quality.json").read_text())
CHECKS = json.loads((OUT / "quality_checks.json").read_text())
STACK = all(find_spec(lib) for lib in ["numpy", "pandas", "scipy", "sklearn", "pypdf"])


class PublicSalinityAudit(unittest.TestCase):
    def test_protocols_and_privacy(self):
        self.assertEqual(CHECKS["parent_sha256"], BASE["predictions_sha256"])
        for report, filename in [(BASE, "quality_protocol.md"), (CHECKS, "quality_checks.md")]:
            self.assertEqual(
                report["protocol_sha256"],
                hashlib.sha256((HERE / filename).read_bytes()).hexdigest(),
            )
            self.assertRegex(report["predictions_sha256"], "^[0-9a-f]{64}$")
            for private in [
                '"longitude"',
                '"latitude"',
                '"predictions"',
                '"well_id"',
                '"coordinates"',
            ]:
                self.assertNotIn(private, json.dumps(report).lower())

    def test_targets_and_equal_budgets(self):
        self.assertEqual(BASE["training_n"], 124)
        for target, n, k in [("ec", 71, 18), ("tds", 82, 22)]:
            records = [v for v in BASE["surveys"].values() if v["target"] == target]
            self.assertEqual(sum(v["included"] for v in records), n)
            self.assertEqual(sum(v["quota"] for v in records), k)
            for record in records:
                self.assertEqual(record["quota"], (record["included"] + 3) // 4)
                self.assertAlmostEqual(
                    record["methods"]["uniform"]["expected_hits"],
                    record["passes"] * record["quota"] / record["included"],
                )
                for stats in record["methods"].values():
                    lo, hi = stats["possible_hits"]
                    self.assertLessEqual(lo, stats["expected_hits"] + 1e-10)
                    self.assertLessEqual(stats["expected_hits"], hi + 1e-10)
                    if record["passes"] in [0, record["included"]]:
                        self.assertIsNone(stats["auc"])
            for method, hits in BASE["by_screen"][target]["expected_hits"].items():
                self.assertAlmostEqual(
                    hits, sum(v["methods"][method]["expected_hits"] for v in records)
                )

    def test_unknown_outcomes_restored(self):
        complete = BASE["surveys"]["Oussja"]
        full = CHECKS["oussja_missing"]
        self.assertEqual(full["n"], complete["included"] + full["unknown"])
        self.assertEqual(
            (full["n"], full["quota"], full["passes"], full["unknown"]), (63, 16, 21, 8)
        )
        self.assertEqual(full["hits"]["relative_depth"], {"lower": 11, "upper": 14})
        self.assertEqual(full["hits"]["deeper"], {"lower": 12, "upper": 14})
        self.assertEqual(full["hits"]["higher"], {"lower": 12, "upper": 14})
        self.assertAlmostEqual(full["hits"]["uniform"]["lower"], 16 * 21 / 63)
        self.assertAlmostEqual(full["hits"]["uniform"]["upper"], 16 * 29 / 63)
        self.assertEqual(complete["methods"]["relative_depth"]["expected_hits"], 12)
        self.assertEqual(complete["outside_training_depth"], 53)

    def test_bounds_use_the_same_missing_well_status(self):
        paired = CHECKS["oussja_relative_depth_minus_comparator"]
        self.assertEqual(paired["deeper"], {"lower": -1, "upper": 0})
        self.assertEqual(paired["higher"], {"lower": -1, "upper": 0})
        self.assertAlmostEqual(paired["uniform"]["lower"], 11 - 16 * 26 / 63)
        self.assertAlmostEqual(paired["uniform"]["upper"], 14 - 16 * 24 / 63)

    def test_repeated_rounds_not_independent_sites(self):
        self.assertEqual(len(CHECKS["mosul"]), 4)
        for round_ in CHECKS["mosul"].values():
            self.assertEqual((round_["n"], round_["quota"]), (8, 2))
            self.assertEqual(round_["hits"]["relative_depth"], {"lower": 1, "upper": 1})


@unittest.skipUnless(STACK, "Requires the Study 08 science dependencies")
class SelectionLogic(unittest.TestCase):
    def test_ties_and_unknowns(self):
        from research.study09 import quality as q
        from research.study09.quality_checks import summary

        scores = [4, 3, 3, 2, 1]
        self.assertEqual(q.share(scores).tolist(), [1, 0.5, 0.5, 0, 0])
        r = summary([3000, float("nan"), 4000, 100, 100], {"rule": {"score": scores}}, 3000)
        self.assertEqual(r["hits"]["rule"], {"lower": 1, "upper": 1.5})
        with self.assertRaises(ValueError):
            q.share([1, 2, 3, float("nan")])

    def test_shared_unknown_in_both_shortlists_cancels(self):
        from research.study09.quality_checks import paired_bounds

        inputs = {
            k: {"score": [4, 3, 2, 1]}
            for k in ["uniform", "deeper", "higher", "raw_depth", "relative_depth"]
        }
        for delta in paired_bounds([float("nan"), 2000, 4000, 3800], inputs, 3000).values():
            self.assertEqual(delta, {"lower": 0, "upper": 0})

    def test_cannot_pass_chemistry_to_predict(self):
        import pandas as pd

        from research.study09 import quality as q

        with self.assertRaisesRegex(ValueError, "Unexpected predictors"):
            q.predict(None, pd.DataFrame(columns=["depth", "elevation", "ec"]), "ec")


if __name__ == "__main__":
    unittest.main()
