"""Freeze regional forecasts before retrieving new outcomes. Run after external.py."""

from external import valid, query, order
from build import OUT
import numpy as np
import json
import zipfile
from regional import training
from validate import label
from screen import stations
from catalog import REGIONS, ROOT
from scipy.stats import rankdata
from scipy.spatial.distance import cdist
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
import pandas as pd
import hashlib
from sources import shapefile, rasterize, from_origin
from pyproj import Transformer
import rasterio

C = ROOT / "data/cache/raw"


# Same grids, material extraction and 1999 rainfall as the previous regional baseline.
def units(x, y):
    left, top = x.min() - 100, y.max() + 100
    labels = [""]
    shapes = []
    for sheet in ("Niagara", "HudsonMohawk", "FingerLakes", "Adirondack"):
        p = C.parent / "fusion" / (sheet + ".zip")
        if not p.exists():
            p = C / (sheet + ".zip")
        with shapefile.Reader(str(p)) as src:
            for row in src.iterShapeRecords(
                bbox=(left, y.min() - 100, x.max() + 100, top)
            ):
                m = row.record.MATERIAL.strip()
                if m not in labels:
                    labels.append(m)
                shapes.append((row.shape.__geo_interface__, labels.index(m)))
    shape = int((top - y.min()) / 30) + 2, int((x.max() - left) / 30) + 2
    grid = rasterize(
        shapes, out_shape=shape, transform=from_origin(left, top, 30, 30), dtype="uint8"
    )
    return np.array(labels)[
        grid[((top - y) / 30).astype(int), ((x - left) / 30).astype(int)]
    ]


def weather(d):
    rain = []
    for i in range(1, 13):
        p = C / f"rain{i:02}.zip"
        with zipfile.ZipFile(p) as z:
            (tif,) = [s for s in z.namelist() if s.endswith(".tif")]
        with rasterio.open(f"zip://{p}!{tif}") as r:
            x, y = Transformer.from_crs(32618, r.crs, always_xy=True).transform(
                d.x, d.y
            )
            rain.append([a[0] for a in r.sample(zip(x, y))])
    q = np.array(rain, dtype=float).T
    assert np.all((q >= 0) & (q < 1000))
    return np.c_[
        q, np.lib.stride_tricks.sliding_window_view(q, 3, axis=1).sum(2).min(1)
    ]


def depths(name, t):
    records = valid()
    x = []
    y = []
    for area in REGIONS:
        if area == name:
            continue
        seen = set()
        table = stations(area)
        for site in sorted(records[area]):
            lab = label(table.loc[site])
            if not lab or lab[0] in seen:
                continue
            seen.add(lab[0])
            x.append(records[area][site][t][0])
            y.append(lab[1])
    pred = LinearRegression().fit(np.log(x).reshape(-1, 1), np.log(y))
    f = np.array([records[name][s][t][0] for s in query(name).index])
    return pred.predict(np.log(f).reshape(-1, 1)), 1 / f


def models(name, grids=None):
    w = training(name)
    d = query(name)
    xy = ["x", "y"]
    a = pd.concat([w[xy], d[xy]])
    n = len(w)
    dist = cdist(d[xy], w[xy])
    assert dist.min() > 1250 and set(w.dec_well_number).isdisjoint(d.well)
    m = units(a.x.to_numpy(), a.y.to_numpy())
    g = np.c_[a.x, a.y, pd.get_dummies(m).to_numpy(dtype=float), weather(a)]
    y = np.log1p(w.gpm.to_numpy())

    def forest(x, y):
        return RandomForestRegressor(
            n_estimators=300, min_samples_leaf=12, random_state=72, n_jobs=3
        ).fit(x, y)

    pred = {}
    pred["neighbors"] = y[dist.argsort(axis=1)[:, :20]].mean(axis=1)
    pred["map_all"] = forest(g[:n], y).predict(g[n:])
    keep = w.rock.gt(0).to_numpy()
    z = np.log(w.rock.to_numpy()[keep])
    X = g[:n][keep]
    pred["map_matched"] = forest(X, y[keep]).predict(g[n:])
    model = forest(np.c_[X, z], y[keep])
    pred["constant_depth"] = model.predict(np.c_[g[n:], np.full(len(d), np.median(z))])
    for t in ["250", "1740"]:
        est, inv = depths(name, t)
        pred["depth_" + t] = model.predict(np.c_[g[n:], est])
        pred["inverse_" + t] = inv
        if grids is not None:
            # Secondary check only. Apply the unchanged fitted model to every
            # combination of map row and within-survey inferred depth.
            size = len(est)
            rows = np.c_[np.repeat(g[n:], size, axis=0), np.tile(est, size)]
            grids[t] = model.predict(rows).reshape(size, size).round(10)
    stats = {
        "query": len(d),
        "train": n,
        "matched_train": len(z),
        "missing_unit": int((m[n:] == "").sum()),
    }
    print(name, stats, flush=True)
    return {
        "info": stats,
        "predictions": {k: v.round(10).tolist() for k, v in pred.items()},
    }


def write_once(path, record):
    b = (json.dumps(record, sort_keys=True, indent=2) + "\n").encode()
    if path.exists():
        if path.read_bytes() != b:
            raise ValueError("Existing predictions changed. Archive separately.")
    else:
        with path.open("xb") as fp:
            fp.write(b)


def freeze():
    regional = OUT / "regional.json"
    if not regional.exists():
        write_once(regional, {k: models(k) for k in REGIONS})
    rec = json.loads(regional.read_text())
    for k in REGIONS:
        ranks = []
        q = order(k)
        for rev in range(2):
            path = OUT / f"{k}0_remote_1740_{rev}.json"
            if not path.exists():
                print("Missing", path.name)
                return
            r = json.loads(path.read_text())
            assert r["model"] == "gpt-6.3-astra"
            ids = q[::-1] if rev else q
            vals = [r["predictions"][f"Q{ids.index(s)}"] for s in query(k).index]
            ranks.append(rankdata(vals))
        rec[k]["predictions"]["astra"] = np.mean(ranks, axis=0).tolist()
        links = query(k).well.to_csv().encode()
        rec[k]["matches_sha256"] = hashlib.sha256(links).hexdigest()
    write_once(OUT / "frozen.json", rec)
    print("Regional and audio predictions frozen")


if __name__ == "__main__":
    freeze()
