"""Compare recipes on development wells only: whole 50 km squares left out of training, five folds.

python develop.py name [name ...]     run the named recipes and log their scores
python develop.py                     list the log
"""

import json
import sys
import time

import numpy as np
import pandas as pd

import recipes
from bench import crossfit, folds, inside, overall
from common import CACHE, OUT

LOG = OUT / "development.json"


def data():
    pos = pd.read_pickle(CACHE / "positions.pkl")
    dev = pd.read_pickle(CACHE / "dev.pkl")
    dev = dev[dev.flow.notna()]
    w = pos.loc[dev.index]
    assert (w.role == "dev").all()
    return w, dev


def run(names, rescore=False):
    w, dev = data()
    y = np.log1p(dev.flow.to_numpy(float))
    xy = w[["x", "y"]].to_numpy()
    square = w.square.to_numpy()
    fold = folds(square)
    dry = recipes.drylands(w.index)
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    for name in names:
        t = time.time()
        if rescore:
            p = np.load(CACHE / f"devpred_{name}.npy")
        else:
            p = recipes.RECIPES[name](w, dev, y, xy, fold)
            np.save(CACHE / f"devpred_{name}.npy", p)
        main, table = inside(y[dry], p[dry], square[dry])
        log[name] = {
            "inside_drylands": round(main, 2),
            "region_drylands": round(float(overall(y[dry], p[dry])), 2),
            "inside_all": round(float(inside(y, p, square)[0]), 2),
            "squares": len(table),
            "wells": int(dry.sum()),
            "minutes": log.get(name, {}).get("minutes") if rescore else round((time.time() - t) / 60, 1),
        }
        print(name, log[name], flush=True)
        LOG.write_text(json.dumps(log, indent=1) + "\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["rescore"]:
        run(list(json.loads(LOG.read_text())), rescore=True)
    elif len(sys.argv) > 1:
        run(sys.argv[1:])
    else:
        for k, v in json.loads(LOG.read_text()).items():
            print(f"{k:28} {v['inside_drylands']:6.2f} {v['region_drylands']:6.2f} {v['inside_all']:6.2f}")
