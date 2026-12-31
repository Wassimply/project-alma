"""Local and redistributable audits for the Study 09 paired comparison."""

import hashlib
import json
import subprocess
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "research/study09"
OUT = ROOT / "results/groundwater/study09"
STACK = all(find_spec(lib) for lib in ["numpy", "scipy", "sklearn"])


def read(name):
    return json.loads((OUT / (name + ".json")).read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class Archive(unittest.TestCase):
    def test_design_integrity(self):
        for name in ["malawi", "electrical"]:
            lock = read(name + "_lock")
            report = read("pilots")[name]
            self.assertEqual(lock["private_lock_sha256"], report["prediction_sha256"])
            self.assertEqual(lock["design"], sha(SRC / "PROTOCOL.md"))
            self.assertEqual(lock["astra"], sha(OUT / ("astra_" + name + ".json")))
            self.assertEqual(lock["reader_total"], lock["reader_valid"])
            self.assertEqual(len(report["outcomes"]), len(lock["tie"]))
            self.assertEqual(sorted(lock["tie"]), list(range(len(lock["groups"]))))

    def test_receipts(self):
        count = 0
        for name in ["malawi", "electrical"]:
            b = read("astra_" + name)
            self.assertEqual(
                b["plan"], json.loads((SRC / "reader_hashes.json").read_text())[name]
            )
            unique = {r["request"] for r in b["rows"]}
            self.assertEqual(len(unique), b["usage"]["calls"])
            count += len(unique)
            for row in b["rows"]:
                self.assertRegex(row["model"], r"^gpt-6\.3-astra(-\d{4}-\d\d-\d\d)?$")
                self.assertTrue(row["answer"]["valid"])
                self.assertTrue(0 <= row["answer"]["p"] <= 1)
        self.assertEqual(count, 139)

    def test_no_sensitive_content(self):
        for p in OUT.glob("*.json"):
            t = p.read_text().lower()
            for key in (
                '"latitude"',
                '"longitude"',
                '"well_id"',
                '"coordinates"',
                '"api_key"',
                "bearer ",
                "data:image",
            ):
                self.assertNotIn(key, t, p.name)

    def test_limits(self):
        self.assertFalse(any(read("pilots")["malawi"]["audit"]["nonempty"].values()))
        self.assertEqual(read("power")["full_family"]["first_possible"], 8)
        self.assertEqual(read("power")["single_test"]["first_possible"], 5)
        self.assertEqual(
            read("power")["full_family"]["rates"]["0.8"]["first_n_at_80pct"], 31
        )

    def test_public_reader_check(self):
        for arm in ("malawi", "electrical"):
            subprocess.run(
                ["node", str(SRC / "astra.mjs"), arm, "--verify"],
                capture_output=True,
                check=True,
            )


@unittest.skipUnless(STACK, "Install the Study 09 numerical environment")
class Scores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(SRC))
        import evaluation as ev
        import numpy as np

        cls.ev = ev
        cls.np = np

    @classmethod
    def tearDownClass(cls):
        sys.path.remove(str(SRC))

    def test_odd_group_and_ties(self):
        self.assertEqual(
            self.ev.shortlist(
                [1] * 8, [1] * 5 + [2] * 3, [4, 3, 2, 1, 0, 5, 6, 7]
            ).tolist(),
            [False] * 3 + [True] * 2 + [False] * 3,
        )
        with self.assertRaises(ValueError):
            self.ev.shortlist([float("nan")], [1], [0])

    def test_shared_unknown_and_opposite_unknown(self):
        a = self.np.array([1, 1, 0, 1], bool)
        b = self.np.array([1, 0, 1, 1], bool)
        self.assertEqual(
            self.ev.gain_bounds([None, 1, 0, None], a, b), [100 / 3, 100 / 3]
        )
        self.assertEqual(
            self.ev.gain_bounds([1, None, None, 0], a, b), [-100 / 3, 100 / 3]
        )
        with self.assertRaises(ValueError):
            self.ev.gain_bounds([0, 0, 0, 0], a, ~a)

    def test_no_label_dependence(self):
        v = self.np.arange(8)
        g = [0] * 8
        s = self.ev.shortlist(v, g, v)
        for y in ([None] * 8, [1] * 8, [0] * 8):
            self.ev.gain_bounds(y, s, s)
            self.assertEqual(self.ev.shortlist(v, g, v).tolist(), s.tolist())

    def test_independent_survey_test(self):
        self.assertEqual(self.ev.exact_area_test([1] * 4, [2] * 4, 1)["p"], 0.0625)
        self.assertFalse(self.ev.exact_area_test([1] * 7, [1] * 7)["reliable"])
        self.assertTrue(self.ev.exact_area_test([1] * 8, [1] * 8)["reliable"])
        self.assertEqual(
            self.ev.exact_area_test([1] * 8, [2] * 8)["simultaneous_lower_median"], 1
        )
        self.assertEqual(
            self.ev.exact_area_test([1] * 7, [2] * 7)["simultaneous_lower_median"], -100
        )
        self.assertEqual(self.ev.exact_area_test([0] * 8, [1] * 8)["wins"], 0)
        self.assertEqual(
            self.ev.exact_area_test([2] * 8, [3] * 8)["median_interval_95"], [2, 3]
        )

    def test_expensive_measurement_can_lose(self):
        a = self.np.arange(12)
        y = (a >= 8).astype(float)
        free = self.ev.budget_frontier(a, -a, [0] * 12, a, y, 0)
        costly = self.ev.budget_frontier(a, -a, [0] * 12, a, y, 0.25)
        self.assertEqual(free["hits"], [3, 0])
        self.assertEqual(costly["hits"], [0, 0])
        self.assertEqual(costly["cost_per_confirmed"], [None, None])

    def test_replay_paired_selections(self):
        for arm in ("malawi", "electrical"):
            lock = read(arm + "_lock")
            p = read("pilots")[arm]
            d = lock["methods"]
            replay = self.ev.score_all(
                d,
                p["outcomes"],
                lock["groups"],
                p["reference"],
                set(d) - {"relief", "width", "product"},
                tie=lock["tie"],
            )
            for k, row in replay["methods"].items():
                old = p["methods"][k]
                for field in [
                    "confirmed",
                    "unresolved",
                    "picks",
                    "gain_bounds_per100",
                    "common",
                    "tie_range",
                    "equal_budget",
                ]:
                    self.assertEqual(row[field], old[field], (arm, k, field))
                for field in ["brier", "auc", "ap"]:
                    if field in row:
                        self.assertAlmostEqual(row[field], old[field])

    def test_years(self):
        for row in read("diagnostics")["malawi"].values():
            self.assertEqual(row["pairs"], 72)
            self.assertEqual(sum(x["quota"] for x in row["by_year"].values()), 8)


if __name__ == "__main__":
    unittest.main()
