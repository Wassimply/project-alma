"""Language-model readings of map-unit descriptions, as inputs at each well.

For the unit under the well on the 1:100,000 map: the readings of its main (underlying) unit, of its cover unit
if it has one, and the mean reading of main units within 1 km. Readers saw descriptions only (see units.py)."""

import numpy as np
import pandas as pd

from common import CACHE
from units import FIELDS, SETTINGS

USE = [f for f in FIELDS if f != "conf"]


def sample(x, y, geology):
    r = pd.read_pickle(CACHE / "llm_units.pkl")
    r = r[~r.index.duplicated()]
    u = pd.read_csv(CACHE / "geology/units.csv", dtype=str).fillna("")
    k = u[u["map"] == "sa_100k"].drop_duplicates("unit_code").set_index("unit_code")
    code = geology.geo_unit100k.to_numpy()
    main = k.main_unit.reindex(code).fillna("").to_numpy()
    cover = k.cover_code.reindex(code).fillna("").to_numpy()
    f = {}
    m = r.reindex(main)
    c = r.reindex(cover)
    for a in USE + ["conf"]:
        f["llm_m_" + a] = m[a].to_numpy()
    for a in USE:
        f["llm_c_" + a] = c[a].to_numpy()
    f["llm_has_cover"] = (cover != "").astype(float)
    for s in SETTINGS:
        f["llm_set_" + s] = (m.setting.to_numpy() == s).astype(float)
    f["llm_cset"] = c.setting.map({s: i for i, s in enumerate(SETTINGS)}).to_numpy()
    # mean reading of the main unit within 1 km, from the 100 m unit raster
    g = np.load(CACHE / "geology/units_100m.npz", allow_pickle=True)
    codes, labels, maps = g["codes"], [str(v) for v in g["labels"]], [str(v) for v in g["label_map"]]
    lab_main = [k.main_unit.get(c_, "") if m_ == "100k" else "" for c_, m_ in zip(labels, maps)]
    table = r.reindex(lab_main)[["yield", "pore", "fracture", "karst", "clay", "hard", "salt", "fresh"]].to_numpy(float)
    rr = ((-2790000 - y) // 100).astype(int)
    cc = ((x + 320000) // 100).astype(int)
    o = np.arange(-10, 11, 2)
    acc = np.zeros((len(x), table.shape[1]))
    n = np.zeros((len(x), table.shape[1]))
    for i in o:
        for j in o:
            v = table[codes[np.clip(rr + i, 0, codes.shape[0] - 1), np.clip(cc + j, 0, codes.shape[1] - 1)]]
            ok = np.isfinite(v)
            acc += np.where(ok, v, 0)
            n += ok
    near = acc / np.maximum(n, 1)
    near[n == 0] = np.nan
    for t, a in enumerate(["yield", "pore", "fracture", "karst", "clay", "hard", "salt", "fresh"]):
        f[f"llm_1k_{a}"] = near[:, t]
        f[f"llm_1ksd_{a}"] = np.nan  # filled below for the two overall scores only
    del f["llm_1ksd_pore"], f["llm_1ksd_fracture"], f["llm_1ksd_karst"], f["llm_1ksd_clay"], f["llm_1ksd_hard"], f["llm_1ksd_salt"], f["llm_1ksd_fresh"]
    f["llm_rel_yield"] = f["llm_m_yield"] - near[:, 0]  # how the well's own unit compares with its surroundings
    return pd.DataFrame(f).astype("float32")
