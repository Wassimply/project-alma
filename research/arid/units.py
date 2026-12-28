"""Prepare anonymous geology-unit cards for the language-model readers, and join their readings back.

python units.py cards     write batches of unit descriptions (no names, no codes) for the readers
python units.py join      average the readers and write one row of properties per map unit
"""

import re
import sys

import numpy as np
import pandas as pd

from common import CACHE

DIR = CACHE / "llm"
DIR.mkdir(exist_ok=True)
FIELDS = "hard grain sorting pore fracture karst clay salt weathered thick hetero carbonate yield fresh conf".split()
SETTINGS = "alluvial colluvial aeolian lake coastal duricrust clastic carbonate volcanic intrusive metamorphic other".split()


def clean(text):
    t = re.sub(r"^[A-Za-z0-9\\?\-/~_]+:\s*", "", str(text).strip())  # leading unit symbol
    t = re.sub(r"Based on .*?( on [A-Z][A-Z \-]+)?\.?$", "", t).strip()  # mapping note with a sheet name
    t = re.sub(r"\b[A-Z][A-Z\-]{3,}( [A-Z][A-Z\-]{3,})* (sheet|map)s?\b\.?", "", t).strip()
    return t


def table():
    """One row per unit that needs reading: main units and cover units found at wells on the 1:100,000 map."""
    u = pd.read_csv(CACHE / "geology/units.csv", dtype=str).fillna("")
    k = u[u["map"] == "sa_100k"]
    at = set(pd.read_pickle(CACHE / "feat_geology.pkl").geo_unit100k)
    ka = k[k.unit_code.isin(at)]
    rows = {}
    own = k.drop_duplicates("unit_code").set_index("unit_code")
    for m in sorted(set(ka.main_unit) - {""}):
        r = own.loc[m] if m in own.index else k[k.main_unit == m].iloc[0]
        rows[m] = (r.age, clean(r.description))
    cover = k[k.cover_code != ""].drop_duplicates("cover_code").set_index("cover_code")
    for c in sorted(set(ka.cover_code) - {""}):
        if c in rows:
            continue
        if c in own.index:
            rows[c] = (own.loc[c].age, clean(own.loc[c].description))
        else:
            rows[c] = ("", clean(cover.loc[c].cover_description))
    t = pd.DataFrame([(k_, a, d) for k_, (a, d) in rows.items()], columns=["unit", "age", "description"])
    return t


def cards(batches=4):
    t = table().sample(frac=1, random_state=11).reset_index(drop=True)
    t["card"] = np.random.default_rng(11).permutation(np.arange(1000, 1000 + len(t)))
    t.to_csv(CACHE / "llm_key.csv", index=False)  # kept outside the readers' folder
    for b, part in enumerate(np.array_split(t, batches)):
        for reader in ("a", "b"):
            p = part.sample(frac=1, random_state=3 if reader == "a" else 8)
            p[["card", "age", "description"]].to_csv(DIR / f"cards_{reader}{b}.csv", index=False)
    print(len(t), "units,", (t.description.str.len() < 15).sum(), "with almost no text")


def join():
    key = pd.read_csv(CACHE / "llm_key.csv", dtype={"unit": str}).set_index("card")
    parts = []
    for p in sorted(DIR.glob("read_*.csv")):
        r = pd.read_csv(p)
        r["reader"] = p.stem[5]
        parts.append(r)
    r = pd.concat(parts)
    r = r[r.card.isin(key.index)]
    num = r[["card", "reader"] + FIELDS].copy()
    num[FIELDS] = num[FIELDS].apply(pd.to_numeric, errors="coerce")
    wide = num.pivot_table(index="card", columns="reader", values=FIELDS)
    agree = {f: round(float(wide[f].replace(-1, np.nan).corr(method="spearman").iloc[0, 1]), 2) for f in FIELDS}
    print("readers", r.groupby("reader").card.nunique().to_dict(), "of", len(key))
    print("agreement between readers (rank correlation):", agree)
    mean = num.replace(-1, np.nan).groupby("card")[FIELDS].mean()
    sett = r.groupby("card").setting.first()
    out = mean.join(sett)
    out.index = key.loc[out.index, "unit"]
    out.to_pickle(CACHE / "llm_units.pkl")
    print(out.describe().T[["count", "mean"]].round(2).to_string())


if __name__ == "__main__":
    {"cards": cards, "join": join}[sys.argv[1]]()
