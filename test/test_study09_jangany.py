"""Offline checks for grouped cross-instrument prediction in Madagascar."""

import json
import sys
import unittest
from importlib.util import find_spec

if sys.version_info < (3, 11) or not all(
    find_spec(x) for x in ["numpy", "pandas", "scipy", "sklearn"]
):
    raise unittest.SkipTest("Numerical checks use the Study 09 Python environment")

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from research.study09 import jangany as j


def explicit_fit(x, y, groups):
    prediction = np.full(len(groups), np.nan)
    for line in np.unique(groups):
        train = groups != line
        model = make_pipeline(StandardScaler(), Ridge(alpha=x.shape[1]))
        model.fit(x[train], y[train])
        prediction[~train] = model.predict(x[~train])
    return prediction


class JanganyTests(unittest.TestCase):
    def setUp(self):
        self.lines = np.repeat([1, 2, 3], [3, 4, 5])
        rng = np.random.default_rng(111)
        self.x = rng.normal(size=(len(self.lines), 17))
        self.x[:, 0] = 5
        self.y = rng.normal(size=len(self.lines))

    def test_no_target_leakage_and_scaling(self):
        h = j.ridge_operator(self.x, self.lines)
        np.testing.assert_allclose(
            h @ self.y, explicit_fit(self.x, self.y, self.lines), atol=1e-10
        )
        for line in np.unique(self.lines):
            mask = self.lines == line
            altered = self.y.copy()
            altered[mask] += 500
            np.testing.assert_array_equal((h @ altered)[mask], (h @ self.y)[mask])
            self.assertFalse(h[mask][:, mask].any())

    def test_rotated_operator_matches_independent_refits(self):
        h = j.ridge_operator(self.x, self.lines)
        orders = j.rotations(self.lines, 20)
        self.assertTrue((orders != np.arange(len(self.lines))).all())
        self.assertTrue((self.lines[orders] == self.lines).all())
        for p in orders:
            np.testing.assert_array_equal(np.sort(p), np.arange(len(p)))
        expected = [
            np.mean(np.abs(explicit_fit(self.x[p], self.y, self.lines) - self.y))
            for p in orders
        ]
        np.testing.assert_allclose(
            j.rotated_errors(h, self.y, orders), expected, atol=1e-10
        )
        with self.assertRaises(ValueError):
            j.rotations(np.array(["a", "b", "b"]))

    def test_geometric_average_uses_only_10_to_40_m(self):
        log = np.ones(68)
        log[37:52] = 10
        log[52:67] = 1
        log[52:57] = [900, 3, 6, 12, 750]
        self.assertAlmostEqual(np.exp(j.target(log)), 6)
        log[37:52] = 1
        with self.assertRaises(ValueError):
            j.target(log)

    def test_bad_channel_metadata_and_flat_axes(self):
        f = {"CH0_ID": "UD", "CH1_ID": "NS", "CH2_ID": "EW"}
        a = np.zeros((240000, 3))
        with self.assertRaises(ValueError):
            j.quality_signal(a, 200, f)
        a[:] = np.arange(len(a))[:, None]
        with self.assertRaises(ValueError):
            j.quality_signal(a, 200, f)
        a[:, 1] *= 2
        a[:, 2] *= 3
        self.assertEqual(j.quality_signal(a, 200, f), 1)
        with self.assertRaises(ValueError):
            j.quality_signal(a, 200, {"CH0_ID": "EW", "CH1_ID": "NS", "CH2_ID": "UD"})

    def test_published_line_results(self):
        j.verify()
        r = json.loads(j.DEST.read_text())
        self.assertEqual(r["qc"]["new_calls"], 0)
        self.assertEqual(r["qc"]["used_astra_records"], 70)
        self.assertEqual(r["qc"]["verified_astra_records"], 76)
        self.assertEqual(r["rotations"], 2000)
        self.assertEqual(r["primary"], "curve_600")
        for k, m in r["methods"].items():
            self.assertEqual(len(m["change_omit_line_pct"]), len(r["line_sizes"]))
            if k != j.REF:
                self.assertGreater(m["rotated_as_good_fraction"], 0)
                self.assertLessEqual(m["rotated_as_good_fraction"], 1)
