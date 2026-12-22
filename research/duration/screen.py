"""Find potential follow-up sites without using discharge values."""

from catalog import CACHE, REGIONS, ROOT
import json
import re
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial.distance import cdist


def stations(name):
    skip = 1 if name in ("enfield", "salmon") else 2
    a = pd.read_csv(CACHE / (name + ".csv"), skiprows=skip, encoding="cp1252")
    a = a[a.iloc[:, 1].notna()].copy()
    a["site"] = a.iloc[:, 1].str.replace(" ", "").str.upper()
    if name in ("newfield", "enfield"):

        def deg(v):
            return float(
                np.dot(
                    [float(f) for f in re.findall(r"[0-9.]+", v)], [1, 1 / 60, 1 / 3600]
                )
            )

        a["lat"] = a.Latitude.map(deg)
        a["lon"] = -a.Longitude.map(deg)
    else:
        a["lat"] = a.iloc[:, 2]
        a["lon"] = a.iloc[:, 3]
    assert a.lat.between(42, 45.1).all() and a.lon.between(-77, -73).all()
    return a.set_index("site")


def candidates(name):
    a = stations(name)
    w = pd.read_csv(CACHE / ("north.csv" if name == "salmon" else "south.csv"))
    assert len(w) < 50000 and set(w.columns) == {
        "dec_well_number",
        "latitude",
        "longitude",
    }
    w = w.drop_duplicates("dec_well_number", keep=False)
    tr = Transformer.from_crs(4326, 32618, always_xy=True)
    a["x"], a["y"] = tr.transform(a.lon, a.lat)
    r = cdist(a[["x", "y"]], np.array(tr.transform(w.longitude, w.latitude)).T)
    a["distance"] = r.min(1)
    a["well"] = w.dec_well_number.to_numpy()[r.argmin(1)]
    return a[a.distance <= 250].sort_values("distance").drop_duplicates("well")


def screen():
    report = {}
    all_ids = set()
    for name in REGIONS:
        a = candidates(name)
        print(name, len(a), a.index.tolist()[:5])
        report[name] = {
            "catalog": len(stations(name)),
            "candidate_pairs": len(a),
            "within_100m": int((a.distance <= 100).sum()),
            "median_distance_m": round(float(a.distance.median()), 1)
            if len(a)
            else None,
            "doi": "10.5066/" + REGIONS[name].upper(),
        }
        all_ids.update(a.well)
    report["distinct_wells"] = len(all_ids)
    print(report)
    (ROOT / "results/groundwater/duration/screen.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )


if __name__ == "__main__":
    screen()
