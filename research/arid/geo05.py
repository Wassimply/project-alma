"""Mapped-geology inputs in the form Study 05 used: the unit under the well (the 30 commonest as yes/no),
shares of rock groups within 300 m and 1 km, the coarser map's unit, and distance to faults.
Rock groups come from plain keyword matching on the published descriptions. No language model here."""

import re

import numpy as np
import pandas as pd

from common import CACHE

GROUPS = {
    "sand": r"sand(?!stone)|gravel|alluvi|dune|aeolian|fluvial",
    "clay": r"clay|mud|silt(?!stone)|shale|lacustr|playa|lagoon",
    "carb": r"limestone|calcrete|dolomite|calcarenite|marble|calcareous",
    "sedrock": r"sandstone|quartzite|siltstone|conglomerate|greywacke",
    "cryst": r"granit|gneiss|schist|basalt|volcan|dolerite|gabbro|rhyolite|migmat|granodiorite",
}


def lookup():
    u = pd.read_csv(CACHE / "geology/units.csv", dtype=str).fillna("")
    u["text"] = (u.description + " " + u.cover_description + " " + u.unit_name + " " + u.lithology).str.lower()
    return u


def sample(x, y, geology):
    g = np.load(CACHE / "geology/units_100m.npz", allow_pickle=True)
    codes, labels = g["codes"], [str(v) for v in g["labels"]]
    maps = [str(v) for v in g["label_map"]]
    u = lookup()
    name = {"100k": "sa_100k", "1m": "ga_1m", "2m": "sa_2m"}
    text = {(m, c): t for m, c, t in zip(u["map"], u.unit_code, u.text)}
    member = {
        k: np.array([bool(re.search(p, text.get((name.get(m, ""), c), ""))) for c, m in zip(labels, maps)])
        for k, p in GROUPS.items()
    }
    r = ((-2790000 - y) // 100).astype(int)
    c = ((x + 320000) // 100).astype(int)
    f = {}
    top = geology.geo_unit.value_counts().index[:30]
    for i, k in enumerate(top):
        f[f"surf_{i}"] = (geology.geo_unit == k).to_numpy()
    for k, inside in member.items():
        flag = inside[codes]
        for half, tag in ((3, "300"), (10, "1k")):
            o = np.arange(-half, half + 1, 1 if half == 3 else 2)
            v = sum(
                flag[np.clip(r + i, 0, codes.shape[0] - 1), np.clip(c + j, 0, codes.shape[1] - 1)].astype(int)
                for i in o
                for j in o
            )
            f[f"share_{k}_{tag}"] = v / len(o) ** 2
    order = geology.geo_unit1m.value_counts().index
    f["bed"] = geology.geo_unit1m.map({k: i for i, k in enumerate(order)}).to_numpy()
    f["d_fault"] = np.log1p(geology.geo_fault_m.to_numpy())
    return pd.DataFrame(f).astype("float32")
