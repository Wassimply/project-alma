"""Question 3: the Study 05 learner trained on New York wells with worldwide terrain and drainage inputs only,
applied to South Australian wells with no retraining. Writes one prediction per well to the ignored cache."""

import json

import numpy as np
import pandas as pd

import features
from bench import study05
from common import CACHE, ROOT


def main():
    meta = json.loads((CACHE / "ny_features.json").read_text())
    f = pd.DataFrame(np.load(CACHE / "ny_features.npy"), columns=meta["columns"], index=meta["wells"])
    t = pd.read_pickle(ROOT / "data/cache/landscape/train.pkl")
    t = t[t.yield_test_average_discharge.between(0, 5000)]
    sa = features.table(["shape", "streams"])
    use = list(sa.columns)
    assert set(use) <= set(f.columns), set(use) - set(f.columns)
    y = np.log1p(t.yield_test_average_discharge.to_numpy(float))
    p = study05(f.loc[t.dec_well_number.astype(str), use].to_numpy(), y, sa.to_numpy())
    pd.Series(p, index=sa.index, name="ny").to_pickle(CACHE / "ny_transfer.pkl")
    print(len(t), "New York wells,", len(use), "inputs,", len(sa), "South Australian wells")


if __name__ == "__main__":
    main()
