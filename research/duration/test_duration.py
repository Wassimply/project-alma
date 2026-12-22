"""Offline checks for site-independent site splits, packet contents and scores."""

import json
import hashlib
import unittest
import numpy as np
from scipy.io import wavfile
from scipy.spatial.distance import cdist
from build import AREAS, folds, groups, OUT
from catalog import CACHE, REGIONS
from evaluate import measure
from external import query
from regional import training
from screen import candidates


def result(name):
    return json.loads((OUT / (name + ".json")).read_text())


class TestDuration(unittest.TestCase):
    def test_pair_scoring(self):
        y = np.array([1, 1, 3, 4])
        for guess, truth in [(y, 1), (-y, 0), (y * 0, 0.5)]:
            s = measure([(y, guess)])
            self.assertEqual(s["pairs"], 5)
            self.assertEqual(s["concordance"], truth)

    def test_spatial_separation(self):
        data = dict(groups())
        for k in AREAS:
            d = data[k]
            tests = []
            for tag, g in folds().items():
                if not tag.startswith(k):
                    continue
                p = d[["x", "y"]]
                self.assertGreater(
                    cdist(p.loc[g["test"]], p.loc[g["local"]]).min(), 1500
                )
                self.assertEqual(len(g["local"]), len(g["remote"]))
                tests += g["test"]
            self.assertCountEqual(tests, d.index)

    def test_paired_recordings(self):
        # The exact same query waveform must appear in both conditions.
        for group in folds():
            for rev in (0, 1):
                for t in (250, 1740):
                    tables = []
                    for origin in ("local", "remote"):
                        path = CACHE / f"{group}_{origin}_{t}_{rev}.json"
                        rows = json.loads(path.read_text())
                        tables.append(rows)
                        for j, r in enumerate(rows):
                            self.assertEqual(
                                set(r),
                                {"id", "gpm", "start"} if j < 6 else {"id", "start"},
                            )
                            self.assertAlmostEqual(r["start"], j * (t / 125 + 0.25))
                    self.assertEqual(tables[0][6:], tables[1][6:])
                    for axis in range(3):

                        def raw(origin, n):
                            fs, x = wavfile.read(
                                CACHE / f"{group}_{origin}_{n}_{rev}.{axis}.wav"
                            )
                            self.assertEqual(fs, 16000)
                            a = x.reshape(len(rows), n * 128 + 4000)
                            self.assertFalse(a[:, -4000:].any())
                            return a[:, :-4000]

                        np.testing.assert_array_equal(
                            raw("local", t)[6:], raw("remote", t)[6:]
                        )
                        if t == 1740:
                            for kind in ("local", "remote"):
                                np.testing.assert_array_equal(
                                    raw(kind, 250),
                                    raw(kind, 1740)[:, 745 * 128 : -745 * 128],
                                )

    def test_independent_holdout(self):
        selected = set().union(*(set(candidates(n).well) for n in REGIONS))
        self.assertEqual(len(selected), 57)
        testids = set()
        for area in REGIONS:
            d = query(area)
            w = training(area)
            self.assertFalse(selected.intersection(w.dec_well_number))
            self.assertGreater(cdist(d[["x", "y"]], w[["x", "y"]]).min(), 1250)
            self.assertFalse(testids.intersection(d.well))
            testids.update(d.well)
        self.assertEqual(len(testids), 50)

    def test_field_records(self):
        st = result("stability")
        self.assertEqual(len(st["days"]), 9)
        self.assertEqual(len({(r["station"], r["date"]) for r in st["days"]}), 9)
        self.assertEqual(st["valid_hours"], sum(r["hour_pairs"] for r in st["days"]))
        self.assertTrue(
            all(0 < r["hour_pairs"] <= r["valid_blocks"] // 2 <= 6 for r in st["days"])
        )

    def test_coverage(self):
        files = list(OUT.glob("*_remote_*.json")) + list(OUT.glob("*_local_*.json"))
        self.assertEqual(len(files), 56)
        for f in files:
            rows = json.loads((CACHE / f.name).read_text())
            r = json.loads(f.read_text())
            self.assertEqual(r["model"], "gpt-6.3-astra")
            self.assertEqual(
                set(r["predictions"]), {v["id"] for v in rows if "gpm" not in v}
            )
            self.assertTrue(all(0 <= x <= 100 for x in r["predictions"].values()))
        self.assertEqual(
            result("holdout")["prediction_sha256"],
            hashlib.sha256((OUT / "frozen.json").read_bytes()).hexdigest(),
        )


if __name__ == "__main__":
    unittest.main()
