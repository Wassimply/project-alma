"""python -m unittest test_landscape"""

import unittest

import numpy as np
import pandas as pd
from flow import compare
from paper_checks import bootstrap

from depth import ordered, usgs
from recordings import parse
from stations import well_name


def export(extra):
    """A small text export with 0 to 3 columns after the three velocity and three acceleration ones."""
    n = 6 + extra
    units = b"[mm/s]\t" * 3 + b"[g]\t" * 3 + b"[count]\t" * extra
    v = np.arange(4 * n).reshape(4, n)
    rows = "\n".join("\t".join(map(str, r)) for r in v)
    return b"Sampling rate:\t128 Hz\nNS\tEW\tZ\t\n" + units + b"\n" + rows.encode(), v


class Landscape(unittest.TestCase):
    def test_extra_columns_do_not_shift_the_axes(self):
        for extra in range(4):
            b, v = export(extra)
            got, rate = parse(b)
            np.testing.assert_array_equal(got, v[:, :3])
            self.assertEqual(rate, 128)

    def test_grouped_bootstrap_matches_pair_resampling(self):
        # Ties in flows are excluded. Predictions that tie earn half a point.
        rng = np.random.default_rng(35)
        w = pd.DataFrame(dict(area=np.repeat(["a","b"], 28),
                              x=np.tile(np.arange(28)*800, 2), y=np.zeros(56),
                              gpm=rng.integers(0,5,56), new=rng.integers(0,4,56),
                              earlier=rng.integers(0,4,56)))
        keys = ["earlier", "new"]
        point, rows, _, _ = compare(w, keys, 200)
        grouped = bootstrap(w, keys, draws=200)
        for key in keys:
            np.testing.assert_allclose(grouped["ranking"][key],
                [point[key], *np.percentile(rows[key], [2.5,97.5])], atol=0.000051)
        np.testing.assert_allclose(grouped["gain"]["earlier"][1:],
            np.percentile(rows.new - rows.earlier, [2.5,97.5]), atol=0.000051)

    def test_one_well_under_two_spellings(self):
        self.assertEqual(well_name("RE 123"), well_name("RE00123"))
        self.assertEqual(well_name(float("nan")), "")

    def test_ranking_and_depth(self):
        z, one = np.array([1.0, 2, 3]), np.array(["a", "a", "a"])
        self.assertEqual(ordered(z, z, one), 100)
        self.assertEqual(ordered(-z, z, one), 0)
        self.assertEqual(ordered(np.zeros(3), z, one), 50)
        self.assertAlmostEqual(np.exp(usgs(0.0)) - 3, 366.85, places=2)


if __name__ == "__main__":
    unittest.main()
