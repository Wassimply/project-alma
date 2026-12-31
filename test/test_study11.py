"""Only planning calculations and inventory checks. No site outcomes."""
import unittest
from pathlib import Path

from research.study11.power import areas_needed


class Planning(unittest.TestCase):
    def test_scenarios_in_design(self):
        self.assertEqual(areas_needed(10, 15), 28)
        self.assertEqual(areas_needed(5, 15), 109)
        self.assertLess(areas_needed(10, 15, decisions=1), areas_needed(10, 15))
        self.assertLess(areas_needed(10, 15), areas_needed(10, 20))

    def test_invalid_scenarios(self):
        for gain, sd, decisions in [(0, 5, 6), (10, 0, 6), (5, 10, 0), (5, 10, 2.5)]:
            with self.assertRaises(ValueError):
                areas_needed(gain, sd, decisions=decisions)

    def test_plan_and_site_share_text(self):
        root = Path(__file__).resolve().parents[1]
        plan = (root / "research/study11/PLAN.md").read_text()
        site = (root / "docs/study-11.html").read_text()
        for heading in plan.splitlines():
            if heading.startswith("#"):
                self.assertIn(heading.lstrip("# "), site)
        self.assertNotIn("study-11.pdf", site)
        self.assertIn("0.4 m³/h", site)
        self.assertIn("before drilling", site)
