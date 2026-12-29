"""Supplementary transfer benchmark. Store only aggregates and prediction fingerprints."""

import gzip
import hashlib
import json
import sys

import numpy as np
import pandas as pd
from benchmark import estimate, splits, squares, summary
from fetch import CACHE, HERE, OUT, digest, fetch
from pyproj import Transformer
from scipy.spatial import cKDTree
from surveys import iraq_inputs


def raster_summary(grid, r, c):
    level = float(grid[r, c])
    assert np.isfinite(level) and level > -32000
    values = [level]
    for size in (4, 15, 50, 150):
        a = grid[r - size : r + size + 1, c - size : c + size + 1]
        assert a.shape == (2 * size + 1, 2 * size + 1)
        a = a[np.isfinite(a) & (a > -32000)].astype(float)
        assert len(a)
        values.extend([a.mean(), a.std(), level - a.mean(), level - a.min(), a.max() - level])
    return values


def kenya_dem(k):
    tiles = [
        CACHE / e["file"]
        for e in json.loads((HERE / "kenya_sources.json").read_text())
        if e["file"].endswith(".gz")
    ]
    grid = np.full((5 * 3600 + 1, 6 * 3600 + 1), -32768, np.int16)
    for fn in tiles:
        row, col = (5 - int(fn.name[1:3])) * 3600, (int(fn.name[4:7]) - 34) * 3600
        with gzip.open(fn, "rb") as f:
            grid[row : row + 3601, col : col + 3601] = np.frombuffer(f.read(), dtype=">i2").reshape(
                3601, 3601
            )
    return np.array(
        [
            raster_summary(grid, round((6 - lat) * 3600), round((lon - 34) * 3600))
            for lat, lon in k[["latitude", "longitude"]].values
        ]
    )


def australia_training():
    p = CACHE.parent / "arid"
    d = pd.read_pickle(p / "dev.pkl")
    xy = pd.read_pickle(p / "positions.pkl").loc[d.index]
    assert set(xy.role) == {"dev"}
    d = d[d.DRILL_DATE.ge("2019-01-01") & d.MAX_DEPTH.gt(0)]
    xy = xy.loc[d.index]
    d = d[~xy.duplicated(["x", "y"], keep=False)]
    dry = d.STAT_DESC.eq("DRY")
    wet = ~dry & d.YIELD.gt(0)
    neg = dry & ~(d.SWL.gt(0) | d.YIELD.gt(0) | d.TDS.gt(0))
    ids = d.index[wet | neg]
    for key in ["shape", "sat", "llm"]:
        ids = ids[pd.read_pickle(p / f"feat_{key}.pkl").reindex(ids).notna().any(axis=1)]
    grid = np.load(p / "dem/dem30.npy", mmap_mode="r")
    frame = json.loads((p / "dem/frame.json").read_text())
    vals = np.asarray(
        [
            raster_summary(grid, int((frame["top"] - y) / 30), int((x - frame["left"]) / 30))
            for x, y in xy.loc[ids, ["x", "y"]].values
        ]
    )
    return vals, wet.loc[ids].values.astype(float)


def located(d):
    return d[d.latitude.between(0.1, 6) & d.longitude.between(33, 40)].reset_index(drop=True)


def coords(d):
    return np.asarray(
        Transformer.from_crs(4326, 32637, always_xy=True).transform(
            d.longitude.to_numpy(), d.latitude.to_numpy()
        )
    ).T


def report(xy, y, scores, rule, unmeasured):
    groups = squares(xy, 50000)
    if len(set(groups)) < 2 or pd.Series(groups).value_counts().max() < 4:
        return {"records": len(y), "eligible": 0}
    est = {key: np.c_[values, np.full(len(y), np.nan)] for key, values in scores.items()}
    res, _ = summary(y, np.array(y), est, groups, np.full(len(y), -1), rule, [rule])
    if unmeasured:
        return res
    extra = {}
    for key in ["local_5", "distant_5"]:
        extra[key] = np.full(len(y), np.nan)
    for tr, te in splits(groups, xy, 2000):
        tr = tr[np.isfinite(y[tr])]
        if len(tr) < 10:
            return res
        order = np.argsort(((xy[te, None] - xy[tr]) ** 2).sum(axis=2), axis=1)
        for key, ix in [("local_5", order[:, :5]), ("distant_5", order[:, -5:])]:
            extra[key][te] = y[tr[ix]].mean(1)
    x, _ = summary(
        y,
        y,
        {k: np.c_[a, np.full(len(y), np.nan)] for k, a in extra.items()},
        groups,
        np.full(len(y), -1),
        "distant_5",
    )
    res["calibration"] = x["methods"]["local_5"]
    return res


def lock(preds):
    file = CACHE / "kenya_predictions.csv"
    raw = preds.to_csv(index=False, float_format="%.12g").encode()
    if file.exists() and file.read_bytes() != raw:
        raise ValueError("Historical prediction mismatch")
    file.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def run():
    manifest = json.loads((HERE / "kenya_sources.json").read_text())
    for item in manifest:
        if "--fetch" in sys.argv:
            fetch(item)
        assert digest(CACHE / item["file"]) == item["sha256"]
    cases = pd.concat(
        [pd.read_csv(CACHE / ("rural_focus_" + n + "_cleaned.csv")) for n in ("marsabit", "turkana")],
        ignore_index=True,
    )
    wells = located(cases)
    xy = coords(wells)
    geo = kenya_dem(wells)
    # Build fixed training sets and predictions before accessing the Kenyan targets in scoring.
    au, da = australia_training()
    iraq, _, dem, _ = iraq_inputs()
    y = (iraq.TDS_mg_L <= 2000).to_numpy(dtype=float)
    status = estimate(au, geo, da)
    terrain = estimate(dem, geo, y)
    depth = wells[["well_depth"]].values
    depth_scores = estimate(iraq[["Well_depth_m"]].values, depth, y)
    pred = pd.DataFrame(
        {
            "status": status,
            "lower": -geo[:, 8],
            "terrain": terrain,
            "higher": geo[:, 0],
            "depth": depth_scores,
        }
    )
    stamp = lock(pred)
    print("Frozen", stamp, flush=True)
    if "--prepare" in sys.argv:
        return
    dry = wells.operation_status.eq("DRY")
    wet = wells["yield"].gt(0) & ~dry
    negative = dry & ~wells[["yield", "first_struck_level", "water_rest_level", "ec"]].gt(0).any(axis=1)
    code = np.where(wet, 1.0, np.where(negative, 0.0, np.nan))
    use = ~wells.duplicated(["latitude", "longitude"], keep=False) & wells.well_depth.gt(0)
    sample = pd.read_csv(CACHE / "rural_focus_water_quality_lab_results.csv")
    labs = located(sample)
    soundings = located(pd.read_csv(CACHE / "rural_focus_ves_points.csv"))
    distance = cKDTree(xy).query(coords(soundings))[0]
    dist, ind = cKDTree(xy).query(coords(labs), k=2)
    unique = (dist[:, 0] <= 25) & (dist[:, 1] > 25)
    ids = ind[:, 0]
    repeated = pd.Series(ids[unique]).duplicated(keep=False).values
    unique[unique] = ~repeated
    surface = labs.site_name.str.contains(
        r"\b(?:river|spring|lake|dam|tap|pan)\b", regex=True, case=False, na=False
    )
    value = pd.to_numeric(labs.tds_ppm, errors="coerce")
    ok = unique & ~surface & value.gt(0)
    tid = ids[ok]
    tds = value[ok].to_numpy()
    ec = pd.to_numeric(labs.ec_ms_cm[ok], errors="coerce").to_numpy()
    ratio = tds[ec > 0] / ec[ec > 0]
    yn = (tds <= 2000).astype(float)
    has = wells.well_depth.to_numpy()[tid] > 0
    result = {
        "audit": {
            "inventory": len(cases),
            "located": len(wells),
            "attempts": int(use.sum()),
            "dry_status": int((dry & use).sum()),
            "dry_strict": int((negative & use).sum()),
            "dry_hole_wording": int(
                (use & negative & wells.operation_status_original.eq("DRY HOLE")).sum()
            ),
            "known_positive": int((wet & use).sum()),
            "sessions": len(sample),
            "located_labs": len(labs),
            "unique_25m": int(unique.sum()),
            "matched": len(tid),
            "depth_available": int(has.sum()),
            "ves_located": len(distance),
            "ves_within100": int((distance <= 100).sum()),
            "ratio_median": float(np.median(ratio)),
            "ratio_close": int((np.abs(ratio / np.median(ratio) - 1) < 0.02).sum()),
            "ratio_count": len(ratio),
            "au_training": len(au),
            "prediction_hash": stamp,
            "rules": digest(HERE / "KENYA.md"),
            "model": digest(HERE / "kenya.py"),
        }
    }
    result["status"] = report(
        xy[use],
        code[use],
        {"relative_low": -geo[use, 8], "australia": status[use]},
        "relative_low",
        False,
    )
    result["chemistry"] = report(
        xy[tid], yn, {"higher_elevation": geo[tid, 0], "iraq": terrain[tid]}, "higher_elevation", False
    )
    result["known_depth"] = report(
        xy[tid[has]],
        yn[has],
        {"higher_elevation": geo[tid[has], 0], "iraq_depth": depth_scores[tid[has]]},
        "higher_elevation",
        True,
    )
    (OUT / "kenya.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run()
