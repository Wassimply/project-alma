"""Paired comparison of saved development predictions: difference in the main score, resampling whole squares."""

import sys

import numpy as np

import recipes
from bench import bootstrap, inside
from common import CACHE
from develop import data


def main(base, others):
    w, dev = data()
    y = np.log1p(dev.flow.to_numpy(float))
    dry = recipes.drylands(w.index)
    sq = w.square.to_numpy()[dry]
    t = {n: inside(y[dry], np.load(CACHE / f"devpred_{n}.npy")[dry], sq)[1] for n in [base] + others}
    b = bootstrap(t, 2000)
    for n in others:
        d = b[n] - b[base]
        print(f"{n:24} minus {base}: {d.mean():+.2f}  ({np.percentile(d, 2.5):+.2f} to {np.percentile(d, 97.5):+.2f})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
