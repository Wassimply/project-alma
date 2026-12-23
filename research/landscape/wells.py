"""Seal the wells near unused recordings, then download outcomes for the other wells only.

python wells.py seal      positions, station lists, sealed list, training outcomes
python wells.py open      flows of the sealed wells; refuses to run before the predictions are frozen
"""

import concurrent.futures as cf
import hashlib
import io
import subprocess
import sys
import time
import urllib.parse

import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree

from common import CACHE, WELLS
from stations import fresh

FIELDS = (
    "dec_well_number,well_depth_feet_bgs,depth_to_bedrock_feet_bgs,"
    "depth_to_groundwater_feet,cased_depth_feet_bgs,yield_test_average_discharge"
)


def query(**q):
    url = WELLS + "?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()})
    for k in range(6):
        r = subprocess.run(
            ["curl", "-s", "-m", "110", "-w", "\n%{http_code}", url],
            capture_output=True,
            text=True,
        ).stdout
        body, code = r.rsplit("\n", 1)
        if code == "200":
            return pd.read_csv(io.StringIO(body), dtype={"dec_well_number": str})
        time.sleep(2 + 2 * k)
    raise SystemExit(f"well service answered {code}")


def outcomes(ids, fields):
    def part(k):
        names = ",".join(f"'{i}'" for i in ids[k : k + 400])
        return query(select=fields, where=f"dec_well_number in ({names})", limit=1000)

    with cf.ThreadPoolExecutor(6) as p:
        return pd.concat(p.map(part, range(0, len(ids), 400)), ignore_index=True)


def positions():
    path = CACHE / "positions.csv"
    if not path.exists():
        w = query(
            select="dec_well_number,county,latitude,longitude",
            where="latitude is not null and yield_test_average_discharge is not null",
            limit=200000,
            order="dec_well_number",
        )
        # The service cuts long answers off without saying so.
        n = query(
            select="count(*)",
            where="latitude is not null and yield_test_average_discharge is not null",
        ).iloc[0, 0]
        assert len(w) == n
        w.to_csv(path, index=False)
    w = pd.read_csv(path, dtype={"dec_well_number": str})
    w["x"], w["y"] = Transformer.from_crs(4326, 32618, always_xy=True).transform(
        w.longitude, w.latitude
    )
    return w.drop_duplicates("dec_well_number", keep=False).reset_index(drop=True)


def seal():
    w, s = positions(), fresh()
    away = cKDTree(s[["x", "y"]]).query(w[["x", "y"]])[0]
    sealed = w[away <= 5000]
    ring = cKDTree(sealed[["x", "y"]]).query(w[["x", "y"]])[0]
    train = w[(away > 5000) & (ring > 1250)]
    ids = sealed.dec_well_number.sort_values()
    ids.to_csv(CACHE / "sealed_ids.csv", index=False)
    print(len(sealed), "sealed,", len(train), "open for training")
    print(hashlib.sha256((CACHE / "sealed_ids.csv").read_bytes()).hexdigest())
    o = outcomes(train.dec_well_number.tolist(), FIELDS)
    assert not set(o.dec_well_number) & set(ids)
    train.merge(o, on="dec_well_number", how="left").to_pickle(CACHE / "train.pkl")


def opened():
    path = CACHE / "sealed_flow.csv"
    if not path.exists():
        assert (CACHE / "frozen_flow.csv").exists(), "freeze the predictions first"
        ids = pd.read_csv(CACHE / "sealed_ids.csv").dec_well_number.tolist()
        outcomes(ids, "dec_well_number,yield_test_average_discharge").to_csv(
            path, index=False
        )
    return pd.read_csv(path).set_index("dec_well_number").yield_test_average_discharge


if __name__ == "__main__":
    seal() if sys.argv[1] == "seal" else print(len(opened()), "flows opened")
