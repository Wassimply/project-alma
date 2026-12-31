"""Offline verifications for the 09A South African chronology rehearsal."""

import json
import sys
import unittest
from importlib.util import find_spec

if sys.version_info < (3, 11) or not all(
    find_spec(x) for x in ["numpy", "pandas", "scipy", "sklearn", "pyproj"]
):
    raise unittest.SkipTest("Numerical checks use the Study 09 Python environment")

import numpy as np
import pandas as pd

from research.study09 import south_africa as sa


class SouthAfricanAudit(unittest.TestCase):
    def test_zero_is_not_dry_and_unmeasured_is_unknown(self):
        data = pd.DataFrame(
            {
                "strike": [0, 0, 1, 1],
                "explicit_dry": [0, 1, 0, 0],
                "airlift_lps": [0, 0, 0.8, np.nan],
            }
        )
        y = sa.outcomes(data)
        np.testing.assert_allclose(y[sa.TARGETS[0]], [0, 0, 1, np.nan])
        np.testing.assert_allclose(y[sa.TARGETS[1]], [np.nan, 0, 1, 1])
        data.loc[3, "explicit_dry"] = 1
        with self.assertRaises(ValueError):
            sa.outcomes(data)

    def test_shared_unknowns_and_nonoverlap(self):
        effect = sa.compare([np.nan, np.nan, 1], [1, 0, 1], [1, 1, 0])
        self.assertEqual(effect["gain_per_100_bounds"], [0, 50])
        self.assertEqual(effect["unknown_selected"], 1)
        effect = sa.compare([1, np.nan, 0], [1, 1, 0], [0, 1, 1])
        self.assertEqual(effect["gain_per_100_bounds"], [50, 50])
        with self.assertRaises(ValueError):
            sa.compare([1, 1], [1, 1], [1, 0])

    def test_chronology_and_linked_attempts(self):
        # A past attempt shares the target cluster. A same-day result is also forbidden.
        sites = pd.DataFrame(
            {
                "town": ["example"] * 9,
                "date": [f"2010-03-{day:02d}" for day in range(1, 8)]
                + ["2010-04-01", "2010-04-01"],
                "cluster": [0, 1, 2, 3, 4, 4, 5, 6, 5],
                "x": np.arange(9) * 500,
                "y": 0,
            }
        )
        y = pd.Series(np.arange(9) % 2, dtype=float)
        support, distance = sa.support_ids(sites, [8], y)
        self.assertEqual(list(support), [5, 3, 2, 1, 0])
        self.assertGreater(distance.min(), sa.GAP_M)
        y.loc[7:] = np.nan
        self.assertEqual(list(sa.support_ids(sites, [8], y)[0]), list(support))
        y.loc[2] = np.nan
        self.assertIsNone(sa.support_ids(sites, [8], y)[1])

    def test_location_check_and_transitive_link(self):
        sites = pd.DataFrame(
            {
                "town": "example",
                "group": ["a", "a", "b", "c"],
                "lon": [25.0, 25.02, 25.021, 25.4],
                "lat": -32.0,
            }
        )
        filtered = sa.group_sites(sites)
        self.assertEqual(filtered.index.tolist(), [0, 1, 2])
        self.assertEqual(filtered.cluster.nunique(), 1)

    def test_hidden_labels_have_no_effect(self):
        x = pd.DataFrame(np.random.default_rng(15).normal(size=(10, 4)))
        y = pd.Series(np.arange(10) % 2, dtype=float)
        a = sa.estimate(x, y, range(6), range(6, 10))
        y.loc[6:] = 1 - y.loc[6:]
        b = sa.estimate(x, y, range(6), range(6, 10))
        for name in a:
            np.testing.assert_array_equal(a[name], b[name])
        with self.assertRaises(ValueError):
            sa.estimate(x, y, range(6), range(5, 10))

    def test_anonymous_aggregate_release(self):
        sa.verify()
        summary = json.loads(sa.DEST.read_text())
        self.assertEqual(
            sum(row["reported"] for row in summary["inventory"].values()), 36
        )
        self.assertEqual(summary["uniform_reference"]["expected_count"], 5.5)
        self.assertAlmostEqual(
            summary["uniform_reference"]["chance_of_at_least_logistic_count"],
            26 / 51,
            places=6,
        )
        self.assertFalse(
            {"date", "lon", "lat", "group", "source_key", "key"}
            & set(pd.read_csv(sa.PICKS).columns)
        )
