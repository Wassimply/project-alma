"""Build one table of inputs per group for every development and sealed well. No outcome is read here.

python features.py shape streams sat geology geophysics climate world
"""

import importlib
import sys

import numpy as np
import pandas as pd

from common import CACHE


def wells():
    w = pd.read_pickle(CACHE / "positions.pkl")
    return w[w.role.isin(["dev", "sealed"]) & (w.scored | w.has_tds)]


def _shape(x, y):
    import warnings

    import terrain

    warnings.simplefilter("ignore", RuntimeWarning)
    return terrain.shape(x, y)


def build(group):
    path = CACHE / f"feat_{group}.pkl"
    if path.exists():
        return pd.read_pickle(path)
    w = wells()
    if group == "shape":
        import multiprocessing as mp

        cut = np.array_split(np.arange(len(w)), max(1, len(w) // 2500))
        xy = [(w.x.to_numpy()[i], w.y.to_numpy()[i]) for i in cut]
        with mp.Pool(8) as p:
            f = pd.concat(p.starmap(_shape, xy), ignore_index=True)
    elif group == "streams":
        import terrain

        f = terrain.streams(w.x.to_numpy(), w.y.to_numpy())
    elif group == "wide":
        import wide

        f = wide.sample(w.x.to_numpy(), w.y.to_numpy())
    elif group == "geo05":
        import geo05

        f = geo05.sample(w.x.to_numpy(), w.y.to_numpy(), build("geology").loc[w.index])
    elif group == "llm":
        import llmgeo

        f = llmgeo.sample(w.x.to_numpy(), w.y.to_numpy(), build("geology").loc[w.index])
    elif group == "sat":
        import aef

        f = aef.sample(w.lon.to_numpy(), w.lat.to_numpy())
    else:
        m = importlib.import_module("src_" + group)
        parts = []
        for i in np.array_split(np.arange(len(w)), max(1, len(w) // 20000)):
            parts.append(m.sample(w.lon.to_numpy()[i], w.lat.to_numpy()[i]).reset_index(drop=True))
        f = pd.concat(parts, ignore_index=True)
    assert len(f) == len(w), (group, len(f), len(w))
    f.index = w.index
    f.to_pickle(path)
    return f


def table(groups):
    return pd.concat([build(g) for g in groups], axis=1)


if __name__ == "__main__":
    for g in sys.argv[1:]:
        f = build(g)
        print(g, f.shape, round(float(f.select_dtypes("number").notna().mean().mean()), 3), flush=True)
