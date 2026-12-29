"""CI can verify the saved study without credentials, data archives or model runtimes."""

import csv
import hashlib
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/groundwater/fieldbench"
HERE = ROOT / "research/fieldbench"


def read(name):
    return json.loads((OUT / f"{name}.json").read_text())


def rows(name):
    with (OUT / f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


def hashfile(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


class FieldBenchmark(unittest.TestCase):
    def test_design_and_run(self):
        design = read("design")
        current = read("environment")["sources"]
        for f in ["PROTOCOL.md", "sources.json", "scenes.json"]:
            self.assertEqual(design[f], hashfile(HERE / f))
        for f in ["reader.json", "pairs.json"]:
            self.assertEqual(design[f], hashfile(OUT / f))
        for f, h in current.items():
            if f.endswith(".py"):
                self.assertEqual(h, hashfile(HERE / f))
        self.assertEqual(read("kenya")["audit"]["rules"], hashfile(HERE / "KENYA.md"))
        self.assertEqual(read("kenya")["audit"]["model"], hashfile(HERE / "kenya.py"))
        self.assertEqual(
            hashfile(OUT / "transfer_predictions.csv"), read("transfer")["audit"]["predictions"]
        )
        self.assertEqual(read("reader")["info"]["index"], design["index.csv"])
        self.assertEqual(read("reader")["info"]["digest"], read("pairs")["digest"])

    def test_quotas_and_predictions(self):
        b = read("benchmarks")
        records = {
            k: b[k] for k in ["bagoue", "california", "california_em", "maysan", "maysan_unflagged"]
        }
        records.update(
            australia=read("australia")["australia"],
            australia_coverage=read("australia")["coverage"],
            transfer=read("transfer"),
        )
        for pop, result in records.items():
            table = rows(pop)
            self.assertEqual(len(table), result["records"])
            self.assertFalse(
                set(table[0]) & {"longitude", "latitude", "owner", "Well_ID", "WellName", "x", "y"}
            )
            folds = defaultdict(set)
            groups = defaultdict(list)
            for row in table:
                folds[row["area"]].add(row["fold"])
                if row["eligible"] == "True":
                    groups[row["area"]].append(row)
            self.assertTrue(all(len(f) == 1 for f in folds.values()))
            self.assertEqual(sum(map(len, groups.values())), result["eligible"])
            for m, v in result["methods"].items():
                chosen = hits = 0
                for group in groups.values():
                    picks = [r for r in group if r[m + "_pick"] == "True"]
                    self.assertEqual(len(picks), (len(group) + 3) // 4)
                    self.assertGreaterEqual(
                        min(float(r[m + "_score"]) for r in picks) + 1e-10,
                        max(float(r[m + "_score"]) for r in group if r not in picks),
                    )
                    chosen += len(picks)
                    hits += sum(int(float(r["outcome"])) for r in picks)
                self.assertEqual((chosen, hits), (v["selected"], v["wins"]))
                expected = 100 * (hits - v["reference_wins"]) / chosen
                self.assertAlmostEqual(v["gain_per_100"], expected)
                if v["reference_wins"]:
                    self.assertAlmostEqual(v["break_even_budget_ratio"], hits / v["reference_wins"])
                self.assertEqual(v["false_selections"], chosen - hits)
                self.assertEqual(v["missed"], result["eligible_successes"] - hits)

    def test_separation_and_source_checks(self):
        b = read("benchmarks")
        for name, buffer in [("maysan", 2000), ("california_em", 500), ("australia", 1250)]:
            frames = b[name] if name in b else read("australia")[name]
            self.assertGreater(min(f["gap_m"] for f in frames["folds"]), buffer)
        self.assertFalse(b["bagoue"]["audit"]["geographic"])
        self.assertEqual(b["bagoue"]["audit"]["zero"], 61)
        self.assertEqual(read("sensitivity")["kenya"]["dry"], 7)
        self.assertEqual(b["maysan"]["eligible_successes"], 22)
        self.assertEqual(b["california_em"]["audit"]["reported"], 94)
        self.assertEqual(
            read("challenge")["electrical"]["positive_groups"]["methods"]["width"]["wins"], 110
        )
        for item in [read("kenya")["status"]["methods"]["australia"], b["maysan"]["methods"]["depth"]]:
            self.assertLess(item["interval"][0], 0)
            self.assertGreater(item["interval"][1], 0)

    def test_original_archived_controls(self):
        b = read("benchmarks")
        d = rows("madagascar")
        self.assertEqual(len({r["station"] for r in d}), 38)
        self.assertTrue(all(float(r["samples"]) / float(r["hz"]) == 1200 for r in d))
        for key in ["peak_250", "peak_600", "peak_1200", "audio_hz"]:
            count = sum(abs(float(r[key]) / float(r["processed_hz"]) - 1) <= 0.2 for r in d)
            self.assertEqual(count, b["madagascar"][key]["within_20pct"])
        self.assertEqual(sum(float(r["drift_1200"]) < float(r["drift_250"]) for r in d), 35)
        self.assertEqual(len({r["file"] for r in read("reader")["rows"]}), 86)
        e = b["california_em"]
        self.assertEqual(e["audit"]["reader_unique"], 1)
        self.assertEqual(e["methods"]["electrical_reader"], e["methods"]["electrical"])
        self.assertEqual(
            e["methods"]["land_depth_electrical_reader"], e["methods"]["land_depth_electrical"]
        )
        cards = rows("pair_checks")
        self.assertEqual(len(cards), 48)
        self.assertEqual(sum(int(c["read_cells"]) for c in cards), 96)
        for side in ["True", "False"]:
            self.assertEqual(sum(int(c["right"]) for c in cards if c["reversed"] == side), 10)

    def test_astra_receipts(self):
        folder = OUT / "astra"
        fingerprints = set()
        tokens = [0, 0, 0]
        for prefix, expected, summary in [
            ("", 172, "summary"),
            ("transfer_", 244, "transfer"),
            ("tracks_", 76, "tracks"),
        ]:
            plan = read("astra/" + prefix + "plan")
            result = read("astra/" + prefix + "responses")
            self.assertEqual(result["plan"], hashfile(folder / (prefix + "plan.json")))
            self.assertEqual(len(result["rows"]), expected)
            self.assertEqual(len(plan["tasks"]), expected)
            self.assertEqual(plan["model"], "gpt-6.3-astra")
            for task, r in zip(plan["tasks"], result["rows"]):
                self.assertEqual((task["task"], task["file"]), (r["task"], r["file"]))
                self.assertEqual(r["model"], plan["model"])
                self.assertRegex(r["sha256"], r"^[0-9a-f]{64}$")
                self.assertNotIn(r["sha256"], fingerprints)
                fingerprints.add(r["sha256"])
                u = r["usage"]
                tokens[0] += u["input_tokens"]
                tokens[1] += u["output_tokens"]
                tokens[2] += u["input_tokens_details"]["cache_write_tokens"]
                if prefix == "tracks_":
                    self.assertEqual(len(set(task["tracks"])), 3)
                    self.assertTrue(all(k.endswith(".wav") for k in task["tracks"]))
            for name, checksum in read("astra/" + summary)["integrity"].items():
                path = (HERE / "astra" if name.endswith((".py", ".mjs", ".md")) else folder) / name
                self.assertEqual(checksum, hashfile(path), name)
        self.assertEqual(len(fingerprints), 492)
        self.assertEqual(tokens, [317972, 29544, 40318])
        self.assertEqual(round((8 * tokens[0] + 40 * tokens[1] + 2 * tokens[2]) / 1e6, 2), 3.81)
        self.assertEqual(
            [r["file"] for r in read("reader")["rows"]], [r["file"] for r in read("astra/reader")["rows"]]
        )
        self.assertEqual(
            [r["image"] for r in read("pairs")["rows"]], [r["image"] for r in read("astra/pairs")["rows"]]
        )

    def test_astra_signal_results(self):
        study = read("astra/transfer")
        exclusions = read("astra/transfer_plan")["counts"]
        self.assertEqual(sum(x["audited"] for x in exclusions.values()), 142)
        for row in exclusions.values():
            self.assertEqual(
                row["audited"], sum(row[k] for k in ("missing", "flat", "outside", "retained"))
            )
        for place, file, counts in [
            ("ny", "new_york", [14, 104, 93, 95, 99]),
            ("jangany", "jangany", [3, 33, 30, 32, 34]),
        ]:
            ds = rows("astra/" + file)
            expected = study[place]
            self.assertEqual(len(ds), expected["n"])
            for field, count in zip(
                ["audio_hz", "curve_hz", "maximum", "interior", "prominence"], counts
            ):
                successes = sum(abs(float(r[field]) / float(r["reference"]) - 1) <= 0.2 for r in ds)
                self.assertEqual(successes, count)
                self.assertEqual(expected["agree"][field], count)
            flag = [
                r
                for r in ds
                if max(
                    float(r["curve_hz"]) / float(r["prominence"]),
                    float(r["prominence"]) / float(r["curve_hz"]),
                )
                > 1.2
            ]
            self.assertEqual(len(flag), read("astra/review")[file]["flagged"])
            self.assertNotIn("site", ds[0])
        d = study["ny"]["contrasts"]["prominence"]
        self.assertLess(d["leave_one"][0], 0)
        self.assertLess(d["interval"][0], 0)
        self.assertGreater(d["interval"][1], 0)
        self.assertGreater(study["ny"]["contrasts"]["audio_hz"]["leave_one"][0], 0)
        tracks = rows("astra/tracks")
        for col, count in [("axes_600", 1), ("axes_1200", 3)]:
            self.assertEqual(
                sum(abs(float(r[col]) / float(r["processed_hz"]) - 1) <= 0.2 for r in tracks), count
            )

    def test_astra_pair_and_threshold_results(self):
        d = rows("astra/pair_checks")
        self.assertEqual(len(d), 48)
        self.assertEqual(sum(int(r["read_cells"]) for r in d), 96)
        pairs = defaultdict(list)
        for r in d:
            pairs[r["pair"]].append(r)
        self.assertEqual(len(pairs), 24)
        for a, b in pairs.values():
            self.assertNotEqual(a["reversed"], b["reversed"])
            self.assertNotEqual(a["chose_A"], b["chose_A"])
            self.assertEqual(a["right"], b["right"])
        self.assertEqual(sum(int(a["right"]) for a, b in pairs.values()), 16)
        self.assertEqual(sum(float(a["centre_rule"]) for a, b in pairs.values()), 15.5)
        e = [r for r in rows("astra/california_em") if r["eligible"] == "True"]
        self.assertEqual(len(e), 43)
        self.assertEqual(sum(float(r["outcome"]) for r in e), 3)
        for k, n in [
            ("reader", 0),
            ("electrical", 1),
            ("electrical_reader", 2),
            ("land_depth", 2),
            ("land_depth_electrical", 2),
            ("land_depth_electrical_reader", 2),
        ]:
            picks = [r for r in e if r[k + "_pick"] == "True"]
            self.assertEqual(len(picks), 14)
            self.assertEqual(sum(float(r["outcome"]) for r in picks), n)

    def test_notebook_and_report(self):
        nb = json.loads((ROOT / "notebooks/12_field_benchmarks.ipynb").read_text())
        cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
        self.assertGreater(len(cells), 5)
        for c in cells:
            self.assertIsNotNone(c["execution_count"])
            self.assertFalse(any(o.get("output_type") == "error" for o in c["outputs"]))
        page = (OUT / "study-08.html").read_text()
        for label in ["SCENARIOS", "TRACK600", "TRACK1200", "NYCHART", "NYAUDIO", "MGLOCAL", "NYPROM"]:
            self.assertNotIn(label, page)
        self.assertIn("104 / 122", page)
        self.assertIn("99 / 122", page)
        self.assertNotIn("fetch(", page)
        self.assertEqual(page.count('<img src="data:image/png'), 2)


if __name__ == "__main__":
    unittest.main()
