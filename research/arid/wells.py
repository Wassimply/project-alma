"""Clean the downloaded well records and split them by position into development, sealed and vault squares.

python wells.py     writes positions.pkl (no outcomes), dev.pkl and sealed.pkl into the ignored cache
"""

import hashlib
import json

import numpy as np
import pandas as pd
from pyproj import Transformer

from common import CACHE, CRS

SQUARE = 50000
ROLES = {0: "dev", 1: "dev", 2: "dev", 3: "dev", 4: "dev", 5: "dev", 6: "sealed", 7: "sealed", 8: "vault", 9: "vault"}
OUTCOMES = ["YIELD", "TDS", "SWL", "MAX_DEPTH", "DRILL_DATE", "STAT_DESC", "AQ_MON", "PURP_DESC"]


def in_mine(lat, lon):  # two uranium mines with hundreds of near-identical wells (position baseline rule)
    a = (lat >= -30.35) & (lat <= -29.95) & (lon >= 139.3) & (lon <= 139.8)
    b = (lat >= -31.85) & (lat <= -31.65) & (lon >= 140.5) & (lon <= 140.8)
    return a | b


def role(name):
    return ROLES[int(hashlib.sha256(name.encode()).hexdigest(), 16) % 10]


def main():
    rows = json.loads((CACHE / "wells_raw.json").read_text())
    w = pd.DataFrame([r for r in rows if r.get("CLASS") == "WW"])
    w = w.dropna(subset=["LAT", "LON"])
    w = w[~in_mine(w.LAT, w.LON)].drop_duplicates("DHNO")
    x, y = Transformer.from_crs(4326, CRS, always_xy=True).transform(w.LON.to_numpy(), w.LAT.to_numpy())
    w["x"], w["y"] = x, y
    w["square"] = [f"{int(a)},{int(b)}" for a, b in zip(x // SQUARE, y // SQUARE)]
    roles = {s: role(s) for s in w.square.unique()}
    w["role"] = w.square.map(roles)
    status = w.STAT_DESC.fillna("").str.upper()
    w["flow"] = np.where(w.YIELD.notna(), w.YIELD, np.where(status == "DRY", 0.0, np.nan))
    w["scored"] = w.flow.notna()
    # exact repeats of position and yield are one record
    w = w[~(w.scored & w.duplicated(["LAT", "LON", "flow"]))]
    w = w.rename(columns={"DHNO": "well", "LON": "lon", "LAT": "lat"}).set_index("well")
    keep = ["lon", "lat", "x", "y", "square", "role", "scored"]
    w["has_tds"] = w.TDS.notna()
    w[keep + ["has_tds"]].to_pickle(CACHE / "positions.pkl")
    cols = ["flow"] + OUTCOMES
    w.loc[w.role == "dev", cols].to_pickle(CACHE / "dev.pkl")
    w.loc[w.role == "sealed", cols].to_pickle(CACHE / "sealed.pkl")
    out = {
        "water_wells": len(w),
        "squares": {r: int(sum(v == r for v in roles.values())) for r in ("dev", "sealed", "vault")},
        "wells_scored": {r: int((w.scored & (w.role == r)).sum()) for r in ("dev", "sealed", "vault")},
        "wells_with_salinity": {r: int((w.has_tds & (w.role == r)).sum()) for r in ("dev", "sealed", "vault")},
    }
    print(json.dumps(out, indent=1))
    (CACHE / "wells_summary.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
