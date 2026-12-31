"""Blocked historical inventories. No drilling status, existing yield or depth in X."""

import gzip
import json

import numpy as np
import pandas as pd
import shapefile
from rasterio.features import rasterize
from rasterio.io import MemoryFile
from rasterio.transform import from_origin, rowcol
from scipy.spatial import cKDTree
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GroupKFold

from .common import (
    CACHE,
    HERE,
    OUT,
    SEED,
    B,
    cells,
    check,
    digest,
    rivers,
    sources,
    terrain,
    write,
    xy,
)


def geology(points):
    # Rasterise the general geology field only. Do not use any aquifer productivity class.
    s = shapefile.Reader(str(CACHE / "hoa.zip"))
    geo = [
        (sr.shape.__geo_interface__, sr.record.KenGLG)
        for sr in s.iterShapeRecords()
        if sr.record.KenGLG
    ]
    labels = sorted(set(label for _, label in geo))
    affine = from_origin(33, 6, 0.001, 0.001)
    a = rasterize(
        [(f, 1 + labels.index(label)) for f, label in geo],
        out_shape=(6001, 7001),
        transform=affine,
        dtype="uint8",
    )
    codes = a[tuple(rowcol(affine, *points.T))]
    return np.eye(len(labels) + 1)[codes], int((codes == 0).sum())


def fault_distance(p):
    pts = []
    for f in json.loads((CACHE / "gem.geojson").read_text())["features"]:
        g = f["geometry"]
        for line in (
            [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        ):
            a = np.asarray(line)[:, :2]
            if not (
                (a[:, 0] > 29) & (a[:, 0] < 44) & (a[:, 1] > -4) & (a[:, 1] < 11)
            ).any():
                continue
            u = xy(a, 32637)
            for x, y in zip(u[:-1], u[1:]):
                pts.append(
                    np.linspace(x, y, int(np.ceil(np.linalg.norm(x - y) / 250)) + 1)
                )
    return cKDTree(np.vstack(pts)).query(p)[0][:, None] / 1000


def climate(points):
    paths = sorted(p for p, _ in sources("kenya") if p.name.startswith("chirps"))
    assert len(paths) == 120
    months = []
    for path in paths:
        with MemoryFile(gzip.decompress(path.read_bytes())) as m, m.open() as ds:
            months.append(ds.read(1)[tuple(rowcol(ds.transform, *points.T))])
    x = np.array(months, dtype=float).reshape(10, 12, -1)
    assert x.min() >= 0
    return np.column_stack(
        [
            x.sum(1).mean(0),
            x.sum(1).std(0),
            x.mean(0).std(0),
            x.mean(0).max(0),
            x.mean(0).min(0),
        ]
    )


def load(require_depth=True):
    check("kenya")
    raw = pd.concat(
        [
            pd.read_csv(p).assign(county=p.name.split("_")[2])
            for p, _ in sources("kenya")
            if p.suffix == ".csv"
        ],
        ignore_index=True,
    )
    loc = raw[raw.latitude.between(0.1, 6) & raw.longitude.between(33, 40)]
    d = loc[
        (~loc.duplicated(["latitude", "longitude"], keep=False))
        & (loc.well_depth.gt(0) if require_depth else True)
    ]
    points = d[["longitude", "latitude"]].to_numpy()
    projected = xy(points, 32637)
    a = terrain(points)
    g, missing = geology(points)
    faults = fault_distance(projected)
    families = {
        "terrain": a,
        "drainage": rivers(points),
        "rain": climate(points),
        "geology": g,
        "fault": faults,
    }
    features = {
        "position": projected,
        "terrain": a,
        "expanded": np.column_stack(list(families.values())),
    }
    for key in list(families)[1:]:
        features["omit_" + key] = np.column_stack(
            [v for k, v in families.items() if k != key]
        )
    assert np.isfinite(features["expanded"]).all()
    dry = d.operation_status.eq("DRY")
    neg = dry & ~d[["yield", "first_struck_level", "water_rest_level", "ec"]].gt(0).any(
        axis=1
    )
    target = np.where(d["yield"].gt(0) & ~dry, 1.0, np.where(neg, 0.0, np.nan))
    explicit = neg & d.operation_status_original.eq("DRY HOLE")
    strict = np.where(neg & ~explicit, np.nan, target)
    return (
        projected,
        features,
        d.county.to_numpy(),
        target,
        strict,
        dict(
            rows=len(raw),
            eligible=len(d),
            positive_depth_by_county=raw.well_depth.gt(0)
            .groupby(raw.county)
            .sum()
            .to_dict(),
            positive=int((target == 1).sum()),
            dry_status=int(neg.sum()),
            explicit_dry=int(explicit.sum()),
            unknown=int(np.isnan(target).sum()),
            missing_geology=missing,
            nearest_active_fault_km_median=np.median(faults),
        ),
    )


def train(x, y, train, test):
    model = ExtraTreesRegressor(
        n_estimators=192, min_samples_leaf=3, max_features=0.8, random_state=SEED
    )
    return model.fit(x[train], y[train]).predict(x[test])


def picks(score, blocks, eligible):
    chosen = np.zeros(len(blocks), bool)
    pool = chosen.copy()
    for b in np.unique(blocks):
        idx = np.flatnonzero((blocks == b) & eligible)
        if len(idx) < 4:
            continue
        pool[idx] = True
        chosen[idx[np.argsort(-score[idx], kind="stable")[: (len(idx) + 3) // 4]]] = (
            True
        )
    return chosen, pool


def bounds(a, b, y):
    diff = a.astype(int) - b.astype(int)
    known = np.nansum(diff * y)
    missing = diff[np.isnan(y)]
    return [
        int(known + np.minimum(missing, 0).sum()),
        int(known + np.maximum(missing, 0).sum()),
    ]


def evaluate(s, y, blocks):
    known = np.isfinite(y)
    choices = {k: picks(v, blocks, known)[0] for k, v in s.items()}
    a = choices["expanded"]
    b = choices["terrain"]
    pool = picks(s["expanded"], blocks, known)[1]
    units = np.unique(blocks[pool])
    hits = {k: int(y[c].sum()) for k, c in choices.items()}
    diff = a.astype(int) - b.astype(int)
    counts = np.array(
        [[a[blocks == j].sum(), np.nansum((diff * y)[blocks == j])] for j in units]
    )
    samples = counts[
        np.random.default_rng(SEED).integers(len(units), size=(B, len(units)))
    ].sum(1)
    a_all, all_pool = picks(s["expanded"], blocks, known | ~known)
    b_all, _ = picks(s["terrain"], blocks, known | ~known)
    delta = hits["expanded"] - hits["terrain"]
    return dict(
        cells=len(units),
        resolved_in_pool=int(pool.sum()),
        positives_in_pool=int(y[pool].sum()),
        slots=int(a.sum()),
        hits=hits,
        all_resolved_brier={
            k: float(np.mean((v[known] - y[known]) ** 2))
            for k, v in s.items()
            if k != "low"
        },
        delta_per_100=100 * delta / a.sum(),
        interval_per_100=np.percentile(
            100 * samples[:, 1] / samples[:, 0], [2.5, 97.5]
        ),
        additional_hits_per_candidate=delta / pool.sum(),
        changed_slots=int((a & ~b).sum()),
        all_candidates=dict(
            n=int(all_pool.sum()),
            slots=int(a_all.sum()),
            unknown_picks=dict(
                terrain=int((~known & b_all).sum()),
                expanded=int((~known & a_all).sum()),
            ),
            extra_hits_bounds=bounds(a_all, b_all, y),
        ),
    )


def run_split(points, features, y, groups, n):
    blocks = cells(points, 50000)
    pred = {k: np.full(len(y), np.nan) for k in features}
    distance = []
    sizes = []
    for train_idx, test in GroupKFold(n_splits=n).split(points, groups=groups):
        fit = train_idx[
            np.isfinite(y[train_idx])
            & (cKDTree(points[test]).query(points[train_idx])[0] >= 2000)
        ]
        assert set(groups[fit]).isdisjoint(groups[test])
        distance.append(cKDTree(points[test]).query(points[fit])[0].min())
        sizes.append([int(len(fit)), int(len(test)), int((y[fit] == 0).sum())])
        for k, x in features.items():
            pred[k][test] = train(x, y, fit, test)
    assert min(distance) >= 2000 and np.isfinite(list(pred.values())).all()
    pred["low"] = -features["terrain"][:, 8]
    report = dict(
        minimum_m=min(distance),
        fold_sizes_train_test_negatives=sizes,
        **evaluate(pred, y, blocks),
    )
    if n == 2:
        report["areas"] = {}
        for g in np.unique(groups):
            idx = groups == g
            report["areas"][g] = evaluate(
                {k: v[idx] for k, v in pred.items()}, y[idx], blocks[idx]
            )
    return report


def run():
    points, x, counties, y, strict, inventory = load()
    result = dict(protocol=digest(HERE / "PROTOCOL.md"), inventory=inventory)
    blocks = cells(points, 50000)
    for label, target, groups, n in [
        ("spatial", y, blocks, 6),
        ("cross_county", y, counties, 2),
        ("explicit_only", strict, blocks, 6),
    ]:
        if len(np.unique(groups)) < n:
            result[label] = {
                "status": "unavailable",
                "reason": "No positive recorded depth in Marsabit.",
            }
            continue
        result[label] = run_split(points, x, target, groups, n)
        a = result[label]
        print(
            label,
            a["slots"],
            a["hits"],
            a["interval_per_100"],
            a["all_candidates"],
            flush=True,
        )
    write(OUT / "kenya.json", result)
    p2, x2, c2, y2, _, inv2 = load(False)
    result["exploratory_no_depth"] = dict(
        inventory=inv2, **run_split(p2, x2, y2, c2, 2)
    )
    write(OUT / "kenya.json", result)


if __name__ == "__main__":
    run()
