"""Portable checks of the retrospective aggregate release and its implementation benchmark."""
import json
from pathlib import Path
import unittest

from research.study11 import drilling as d

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/groundwater/study11"


class DrillingAudit(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((OUT/"benchmark.json").read_text())

    def test_link_excludes_competition_and_inconsistent_positions(self):
        station = dict(cluster=1, easting=0, northing=0, tolerance_m=10)
        a = dict(cluster=1, xy=(20,15), check=(20,15), datum=True)
        self.assertEqual(d.link({1:a},[station],25), {1:station})
        self.assertFalse(d.link({1:a},[station],"local"))
        self.assertFalse(d.link({1:dict(a,datum=False)},[station]))
        self.assertTrue(d.link({1:dict(a,datum=False)},[station],datum=False))
        self.assertFalse(d.link({1:dict(a,check=(20,16))},[station]))
        self.assertFalse(d.link({1:a},[station,dict(station,northing=100)]))
        self.assertFalse(d.link({1:a,2:dict(a,xy=(105,0),check=(99,0))},[station]))
        self.assertFalse(d.link({1:a,"extra":dict(a,xy=(100,0),check=None)},[station]))
        self.assertFalse(d.link({1:a},[dict(station,cluster=2)]))

    def test_source_coverage_and_aggregate_release(self):
        self.assertEqual(set(map(int,json.loads((OUT/"sources.json").read_text()))), set(d.REVIEW))
        self.assertEqual(set(d.REVIEW),set(range(163,177)))
        self.assertEqual(set(self.data),{"scope","planning","electrical","observations",
                                         "scenarios","primary","independent_benchmark"})
        self.assertEqual(self.data["primary"],14)
        self.assertEqual(self.data["observations"],dict(pumping=12,dry_at_depth=1,early_stop=1))
        self.assertEqual(sum(self.data["observations"].values()),self.data["primary"])
        for field in ("easting","northing","target","latitude","longitude","coordinates","xy","reports"):
            self.assertNotIn('"'+field+'"',json.dumps(self.data))

    def test_common_candidates_only(self):
        for mode,expected in [("documented_datum",(7,4,3)), ("assumed_grid",(9,5,4))]:
            s = self.data["scenarios"][mode]
            self.assertEqual(s["sensitivity"]["50"]["either"], expected[0])
            self.assertEqual(s["common_single"]["main_first"],expected[1])
            self.assertEqual(s["common_single"]["field_first"],expected[2])
            self.assertEqual(s["common_earliest"]["lists"],expected[1]+1)
            self.assertEqual(s["common_earliest"]["main_first"],expected[1])
            self.assertEqual(s["resolved_water_dry_lists"],0)
            x = s["common_electrical"]
            self.assertEqual([x[k] for k in ("lists","main_first","field_first","electrical_first",
                                             "uniform_expected")], [3,3,2,1,1])
            self.assertEqual(s["matched_bounds"]["electrical_minus_main"],[-2,0])
            self.assertEqual(s["full_bounds"]["electrical_minus_main"],[-3,1])
        self.assertFalse(self.data["independent_benchmark"]["eligible"])

    def test_release(self):
        web = json.loads((OUT/"web.json").read_text())
        chart = [[r[1] for r in x["rows"]] for x in web["charts"]]
        self.assertEqual(chart,[[12,1,1],[7,2,5]])
        self.assertEqual(web["scale"],self.data["primary"])
        html = (ROOT/"docs/study-11.html").read_text()
        self.assertIn("study-11.pdf",html)
        self.assertIn("ETHIOPIA_PROTOCOL.md",html)
        self.assertIn("PLAN.md",html)
        self.assertEqual((ROOT/"docs/study-11.pdf").read_bytes(),
                         (ROOT/"output/pdf/ALMA-Study-11.pdf").read_bytes())
