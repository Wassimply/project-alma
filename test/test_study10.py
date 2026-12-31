"""Public Study 10 checks. No site cache, network, key or paid inference required."""

import hashlib
import itertools
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/groundwater/study10"
HERE = ROOT / "research/study10"


def read(key):
    return json.loads((OUT / (key + ".json")).read_text())


class Release(unittest.TestCase):
    def test_protocol_and_receipts(self):
        lock = hashlib.sha256((HERE / "PROTOCOL.md").read_bytes()).hexdigest()
        for key in ["ghana", "kenya", "monitoring"]:
            self.assertEqual(read(key)["protocol"], lock)
        for key, calls in [("profile", 45), ("landscape", 46)]:
            p = read("astra_" + key)
            self.assertEqual(p["design"], lock)
            self.assertEqual((len(p["rows"]), p["usage"]["calls"]), (46, calls))
            self.assertEqual(len(set(x["request"] for x in p["rows"])), calls)
            self.assertTrue(
                all(x["model"].startswith("gpt-6.3-astra") for x in p["rows"])
            )
            self.assertEqual(read("ghana")["readers"][key]["usage"], p["usage"])
            subprocess.run(
                ["node", str(HERE / "astra.mjs"), key, "--verify"],
                capture_output=True,
                check=True,
            )

    def test_paired_ranks(self):
        t = read("ghana")["transfer"]
        audit = read("audit")["integrity"]
        self.assertEqual(audit["same_layer3_in_drill_log_and_ves"], 33)
        hits = slots = 0
        for d, r in zip(t["districts"].values(), audit["districts"], strict=True):
            s = d["scores"]["resistivity"]
            self.assertEqual(
                s["unequal_pairs"], sum(r[k] for k in ("correct", "incorrect", "tied"))
            )
            self.assertAlmostEqual(
                s["concordance"], (r["correct"] + 0.5 * r["tied"]) / s["unequal_pairs"]
            )
            selected = s["cutoffs_lpm"]["60"]["hits"]
            self.assertEqual([selected] * 2, r["top_hits_range"])
            hits += selected
            slots += s["slots"]
        self.assertEqual((hits, slots), (12, 12))
        for key, v in t["macro"].items():
            self.assertAlmostEqual(
                v,
                sum(d["scores"][key]["concordance"] for d in t["districts"].values())
                / 2,
            )
        for pair, cv in t["contrasts"].items():
            a, b = pair.split("_minus_")
            self.assertAlmostEqual(cv["delta"], t["macro"][a] - t["macro"][b])

    def test_coverage_and_no_tender_outcomes(self):
        k = read("kenya")
        inv = k["inventory"]
        s = k["spatial"]
        self.assertEqual(
            inv["eligible"], sum(inv[n] for n in ("positive", "dry_status", "unknown"))
        )
        self.assertEqual(k["cross_county"]["status"], "unavailable")
        self.assertEqual(inv["positive_depth_by_county"]["marsabit"], 0)
        self.assertEqual(inv["explicit_dry"], 4)
        self.assertGreaterEqual(s["minimum_m"], 2000)
        self.assertEqual(s["all_candidates"]["extra_hits_bounds"], [-25, 22])
        self.assertAlmostEqual(
            s["delta_per_100"],
            100 * (s["hits"]["expanded"] - s["hits"]["terrain"]) / s["slots"],
        )
        a = read("audit")["turkana"]
        self.assertEqual((a["scheduled"], a["withhold"], a["scored"]), (25, 2, 0))

    def test_seasonal(self):
        q = read("monitoring")
        self.assertEqual((q["mosul"]["sites"], q["mosul"]["visits"]), (8, 24))
        self.assertEqual(q["lodwar_depth_check"]["sites"], 51)
        for key in ["mosul", "lodwar", "lodwar_depth_check"]:
            d = q[key]
            self.assertAlmostEqual(
                d["others"]["mae"] - d["previous"]["mae"], d["mean_saving"]
            )
            self.assertLessEqual(d["previous"]["classification_agreement"], d["visits"])
        self.assertAlmostEqual(
            q["mosul"]["previous"]["mae"],
            sum(t["previous"]["mae"] for t in q["transitions"]) / 3,
        )

    def test_release(self):
        for no in ("09", "10"):
            self.assertEqual(
                (ROOT / f"docs/study-{no}.pdf").read_bytes(),
                (ROOT / f"output/pdf/ALMA-Study-{no}.pdf").read_bytes(),
            )
            text = (ROOT / f"docs/study-{no}.html").read_text()
            self.assertIn("citation_pdf_url", text)
            self.assertNotRegex(text, "NaN|undefined|Infinity")
        nb = json.loads((ROOT / "notebooks/19_study10_benchmark.ipynb").read_text())
        codes = [c for c in nb["cells"] if c["cell_type"] == "code"]
        self.assertTrue(all(c["execution_count"] for c in codes))
        self.assertTrue(
            any("image/png" in o.get("data", {}) for c in codes for o in c["outputs"])
        )
        for file in OUT.glob("*.json"):
            self.assertNotRegex(
                file.read_text(),
                r'(?i)OPENAI_API_KEY|data:image/|"latitude"|"longitude"|/Users/|site_name|well_id',
            )


class Algorithms(unittest.TestCase):
    def setUp(self):
        try:
            import numpy as np

            from research.study10 import kenya, score
        except ModuleNotFoundError as e:
            self.skipTest(str(e))
        self.np = np
        self.kenya = kenya
        self.score = score

    def test_pairs_with_equal_flow_or_prediction(self):
        arr = self.np.array
        self.assertEqual(self.score.concord(arr([2, 2, 1]), arr([2, 1, 1])), 0.75)
        self.assertEqual(self.score.concord(arr([3, 2, 1]), arr([1, 2, 3])), 0.0)

    def test_unknowns_cancel(self):
        arr = self.np.array
        a = arr([1, 0, 1, 1, 0], bool)
        b = arr([0, 1, 1, 0, 1], bool)
        y = arr([1, 0, *([self.np.nan] * 3)])
        values = []
        for bits in itertools.product([0, 1], repeat=3):
            values.append((a.astype(int) - b.astype(int)) @ arr([1, 0, *bits]))
        self.assertEqual(self.kenya.bounds(a, b, y), [min(values), max(values)])

    def test_held_out_labels_have_no_effect(self):
        np = self.np
        x = np.arange(12.0).reshape(6, 2)
        g = np.repeat([0, 1], 3)
        y = np.arange(1.0, 7.0)
        old = self.score.transfer(x, y, g)
        y[:3] = 88
        np.testing.assert_array_equal(old[:3], self.score.transfer(x, y, g)[:3])


if __name__ == "__main__":
    unittest.main()
