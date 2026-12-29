"""Offline regression tests for the published controls."""
import json
import re
from pathlib import Path
import unittest
from evals.score import score, summary, match
from evals.pump_score import pump_scores

ROOT = Path(__file__).resolve().parents[1]

class ResearchTests(unittest.TestCase):
    def test_baseline(self):
        rows = score()
        self.assertEqual([r["id"] for r in rows if not r["passed"]], ["J13"])
        self.assertEqual(summary(rows)["records"], {"cases":8,"passed":8})
        self.assertEqual(rows[-1]["failed"], ["clip"])

    def test_grading(self):
        self.assertFalse(match("savings_m3", 0, None))
        self.assertFalse(match("leak_confirmed", 0, False))
        self.assertTrue(match("stress", ["B","D"], ["D","B"]))
        self.assertFalse(match("stress", ["B","B"], ["B"]))
        self.assertFalse(match("soil", [10,15], [15,10]))
        self.assertTrue(match("change_pct", 39.6, 39.7))
        self.assertFalse(match("change_pct", 39.59, 39.7))

    def test_inputs(self):
        cases = json.loads((ROOT/"evals/cases.json").read_text())
        self.assertEqual(len(cases),13)
        self.assertTrue(all(set(c) == {"id","input","kind","media"} for c in cases))
        self.assertEqual(cases[10]["media"][::-1],cases[11]["media"])
        for case in cases[:8]:
            data = case["input"]
            self.assertEqual(sum(z["daily_water_m3"] for z in data["farm"]["zones"]),
                             data["history"][-1]["water_m3"])

    def test_static_release(self):
        html = (ROOT/"docs/index.html").read_text()
        self.assertIn("media-src 'self' data: https://wassimply.github.io/project-alma/;",html)
        connect = "https://cloudflareinsights.com/cdn-cgi/rum" if "beacon.dataset.cfBeacon" in html else "'none'"
        self.assertIn("connect-src " + connect + ";",html)
        self.assertIn("font-src data:",html)
        self.assertIn('href="alma.css"',html)
        css = (ROOT/"docs/alma.css").read_text()
        self.assertEqual(css.count("data:font/woff2;base64,"),2)
        self.assertIn("SIL OPEN FONT LICENSE",css)
        self.assertIn("npm run live",html)
        self.assertNotIn("api.openai.com",html)
        self.assertIn('"configured":false',html)
        self.assertNotIn("Bearer ",html)
        self.assertNotIn("ALMA_KEY_FILE",html)
        self.assertNotIn("sk-proj-",html)
        assets,_ = json.JSONDecoder().raw_decode(html.split("globalThis.almaDemo=",1)[1])
        papers = list(assets["papers"].values())
        sounds = assets["clips"] + assets["pumpClips"]
        self.assertEqual(len(set(papers)),7)
        self.assertEqual(len(set(sounds)),4)
        for name in papers + sounds:
            self.assertEqual(Path(name).name,name)
            self.assertTrue((ROOT/"docs"/name).read_bytes().startswith(b"%PDF" if name in papers else b"RIFF"))
        self.assertIn("creativecommons.org/licenses/by-sa/4.0/",html)

    def test_research_navigation(self):
        html = (ROOT/"docs/index.html").read_text()
        for notebook in ["notebooks/01_evaluation.ipynb","notebooks/02_pumps.ipynb","notebooks/03_pipe_transfer.ipynb","notebooks/04_layout_shift.ipynb","notebooks/05_position_baseline.ipynb","notebooks/06_test_strength.ipynb"]:
            self.assertIn(notebook.split("/")[1],html)
            cells = json.loads((ROOT/notebook).read_text())["cells"]
            code = [c for c in cells if c["cell_type"]=="code"]
            self.assertTrue(code and all(c["execution_count"] for c in code))
            self.assertFalse(any(out["output_type"]=="error" for c in code for out in c["outputs"]))
        for folder in ["evals","results","test"]:
            self.assertIn("tree/main/"+folder,html)
            self.assertTrue((ROOT/folder).is_dir())

    def test_paper_sources(self):
        """Every reference in each paper is listed once, cited, and opens over HTTPS."""
        for words, listed in (("paper_text.py", "references.json"), ("groundwater_text.py", "references-groundwater.json")):
            text = (ROOT/"evals"/words).read_text()
            sources = json.loads((ROOT/"evals"/listed).read_text())
            cited = {k.strip() for group in re.findall(r"\[@([\w, -]+)\]", text) for k in group.split(",")}
            self.assertEqual(cited, set(sources))
            self.assertTrue(all(s["url"].startswith("https://") and s["text"].endswith(".") for s in sources.values()))
            self.assertNotRegex(text, r"(?i)\bnovel\b|\bbreakthrough\b")

    def test_industrial_recordings(self):
        p=pump_scores()
        self.assertEqual(p['paired_correct'],4)
        self.assertEqual(p['both_orders_correct'],1)
        self.assertEqual(p['control_false_alarms'],2)
        self.assertEqual(p['uncertain'],0)
        for n in range(1,13,3):
            pairs=[json.loads((ROOT/f"results/pumps/baseline/P{k:02d}.json").read_text())
                   for k in range(n,n+3)]
            a,b,control=[(r['a'],r['b']) for r in pairs]
            self.assertEqual(a,b[::-1])
            self.assertTrue(set(a).isdisjoint(control))
            self.assertNotEqual(*control)
