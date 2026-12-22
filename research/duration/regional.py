"""Retrieve training labels only, with a separate, gated scoring download."""

from screen import candidates
from catalog import CACHE, REGIONS
import pandas as pd
from catalog import download
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial.distance import cdist
from pyproj import Transformer

URL = "https://data.ny.gov/resource/6gke-uhe4.csv"


def ids():
    selected = pd.concat([candidates(k) for k in REGIONS]).well
    assert selected.is_unique and selected.str.match(r"^[A-Z0-9]+$").all()
    return "(" + ",".join("'" + x + "'" for x in sorted(selected)) + ")"


def get_training(k):
    where = (
        "latitude between 44.3 and 45.1 and longitude between -74.8 and -73.75"
        if k == "north"
        else "latitude between 42.1 and 42.8 and longitude between -76.95 and -75.8"
    )
    where += (
        " and yield_test_average_discharge >= 0 and dec_well_number not in " + ids()
    )
    params = {
        "$select": "dec_well_number,latitude,longitude,yield_test_average_discharge,depth_to_bedrock_feet_bgs",
        "$where": where,
        "$order": "dec_well_number",
        "$limit": 50000,
    }
    return download(k + "-training.csv", URL, params=params)


def training(area):
    k = "north" if area == "salmon" else "south"
    w = pd.read_csv(CACHE / (k + "-training.csv")).rename(
        columns={
            "yield_test_average_discharge": "gpm",
            "depth_to_bedrock_feet_bgs": "rock",
        }
    )
    a = pd.concat([candidates(n) for n in REGIONS])
    assert (
        len(w) < 50000
        and w.dec_well_number.is_unique
        and not set(w.dec_well_number) & set(a.well)
    )
    w["x"], w["y"] = Transformer.from_crs(4326, 32618, always_xy=True).transform(
        w.longitude, w.latitude
    )
    r = cdist(a[["x", "y"]], w[["x", "y"]]).min(0)
    return w.loc[r > 1250].copy()


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as p:
        list(p.map(get_training, ["north", "south"]))
    for n in ["salmon", "fallcreek"]:
        w = training(n)
        print(n, len(w), sum(w.rock.gt(0)))
