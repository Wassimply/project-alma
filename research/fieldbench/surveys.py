"""Study populations, including explicit exclusions. No outcome-derived input features."""

import io
import json
import zipfile

import numpy as np
import pandas as pd
from benchmark import estimate, fit, squares, summary
from fetch import CACHE, OUT, digest
from instruments import MEDIA, caldata, sections

from earth import maysan, terrain


def reader(task, dest=OUT):
    data = json.loads((dest / "reader.json").read_text())
    assert digest(MEDIA / "index.csv") == data["info"]["index"]
    ix = pd.read_csv(MEDIA / "index.csv", dtype=str)
    for f in ix.file:
        assert digest(MEDIA / f) == f.split(".")[0]
    joined = ix.merge(pd.DataFrame(data["rows"]), on="file", validate="one_to_one")
    assert len(joined) == len(ix) and joined.score.notna().all()
    return joined[joined.task == task].set_index("idx").score


def evaluate(
    name,
    y,
    amt,
    areas,
    xy,
    gap,
    inputs,
    base,
    tracks=None,
    rules=None,
    score_only=(),
    codes=None,
    *,
    dest=OUT,
):
    if xy is not None:
        inputs = {"position": xy, **inputs}
    est, fold, checks = fit(areas, xy, gap, y, amt, inputs, tracks, rules)
    result, raw = summary(y, amt, est, areas, fold, base, score_only, codes)
    raw.to_csv(dest / (name + ".csv"), index=False, float_format="%.12g")
    result["folds"] = checks
    return result


def masked_groups(df):
    # Connect rows sharing masked coordinates OR identical electrical evidence.
    # Masked values are grouping tokens only. No reidentification or map lookup.
    token = np.arange(len(df))
    for fields in [["east", "north"], ["power", "magnitude", "sfi", "ohmS"]]:
        for group in df.groupby(fields, dropna=False).indices.values():
            if len(group) > 1:
                token[np.isin(token, token[group])] = token[group[0]]
    # Balance by group size without access to flow.
    fold = np.zeros(len(df), int)
    sizes = np.zeros(10, int)
    for group in pd.Series(token).value_counts().index:
        j = np.argmin(sizes)
        fold[token == group] = j
        sizes[j] += (token == group).sum()
    return fold, token


def bagoue():
    with zipfile.ZipFile(CACHE / "bagoue.zip") as z:
        files = [z.read(x) for x in z.namelist() if x.endswith(".csv")]
        assert len(files) == 2 and files[0] == files[1]
        assert b"not the real coordinates" in z.read("readme.md")
        df = pd.read_csv(io.BytesIO(files[0]))
        survey_files = sum(k.startswith("_preprocess_ERP/") and k.endswith(".xlsx") for k in z.namelist())
    fold, token = masked_groups(df)
    g = pd.get_dummies(df.geol, dtype=float).values
    el = pd.get_dummies(df[["power", "magnitude", "sfi", "ohmS", "type", "shape"]], dtype=float).values
    design = {"rock_class": g, "electrical": el, "rock_electrical": np.c_[g, el]}
    rate = df.flow.to_numpy()
    assert len(rate) == 431 and np.isfinite(rate).all() and min(rate) == 0
    result = evaluate("bagoue", (rate > 0).astype(float), rate, fold, None, 0, design, "rock_class")
    result["audit"] = {
        "zero": int((rate == 0).sum()),
        "tokens": len(set(token)),
        "profiles": survey_files,
        "sfi_missing": int(df.sfi.isna().sum()),
        "ohms_missing": int(df.ohmS.isna().sum()),
        "geographic": False,
        "flow_units": "m3/h",
    }
    return result


def australian():
    # Only trusted local Study 06 development artifacts. Never load other outcome splits.
    cache = CACHE.parent / "arid"
    dev = pd.read_pickle(cache / "dev.pkl")
    pos = pd.read_pickle(cache / "positions.pkl").loc[dev.index]
    if set(pos.role) != {"dev"}:
        raise ValueError("Unexpected data split")
    eligible = dev.DRILL_DATE.ge("2019-01-01") & dev.MAX_DEPTH.gt(0)
    d = dev.loc[eligible]
    p = pos.loc[d.index]
    unique = ~p.duplicated(["x", "y"], keep=False)
    d, p = d.loc[unique], p.loc[unique]
    dry = d.STAT_DESC.eq("DRY")
    contradicted = d.YIELD.gt(0) | d.SWL.gt(0) | d.TDS.gt(0)
    good = d.YIELD.gt(0) & ~dry
    negative = dry & ~contradicted
    y = np.where(good, 1.0, np.where(negative, 0.0, np.nan))
    rate = np.where(good, d.YIELD, np.where(negative, 0.0, np.nan))

    def get(f):
        return pd.read_pickle(cache / f"feat_{f}.pkl").reindex(p.index).to_numpy(dtype=float)

    land = np.column_stack([get(k) for k in ("shape", "streams", "geo05")])
    sat, llm = get("sat"), get("llm")
    complete = np.isfinite(land).any(axis=1) & np.isfinite(sat).any(axis=1) & np.isfinite(llm).any(axis=1)
    # Cached features were generated only for the earlier scored subset. The all-site
    # position test separately quantifies how severe this selection could be.
    xy = p[["x", "y"]].values
    g = p.square.values
    full = evaluate("australia_coverage", y, rate, g, xy, 1250, {}, "nearby_5")
    x = {
        "land": land,
        "satellite": sat,
        "maps_satellite": np.c_[land, sat],
        "maps_satellite_rock_reader": np.c_[land, sat, llm],
    }
    keep = complete & np.isfinite(y)
    out = evaluate(
        "australia",
        y[keep],
        rate[keep],
        g[keep],
        xy[keep],
        1250,
        {k: v[keep] for k, v in x.items()},
        "nearby_5",
    )
    out["audit"] = {
        "dev": len(dev),
        "dated_depth": int(eligible.sum()),
        "duplicate_rows_removed": int((~unique).sum()),
        "dry_status": int(dry.sum()),
        "conflict": int((dry & contradicted).sum()),
        "positive": int(good.sum()),
        "negative": int(negative.sum()),
        "unknown": int(np.isnan(y).sum()),
        "scored_dry": int((keep & negative).sum()),
        "largest_dry_square": int(p.loc[negative & keep].square.value_counts().max()),
        "missing_inputs": int((~complete).sum()),
        "flow_units": "L/s",
    }
    return out, full


def iraq_inputs():
    d = maysan()
    s = pd.read_csv(CACHE / "satellite.csv")
    assert (s.Well_ID == d.Well_ID).all()
    # Keep one per coordinate by shallowest depth, never by chemistry.
    d = d.sort_values(["Well_depth_m", "Well_ID"]).drop_duplicates(["Longitude_dd", "Latitude_dd"])
    s = s.iloc[d.index, 1:].to_numpy()
    xy = d[["Easting_UTM38N_m", "Northing_UTM38N_m"]].values
    dem = terrain(xy, 32638)
    return d, xy, dem, s


def maysan_study():
    d, xy, dem, s = iraq_inputs()
    rate = d.TDS_mg_L.to_numpy()
    depth = d[["Well_depth_m"]].values
    assert np.isfinite(rate).all() and min(rate) > 0
    inputs = {
        "terrain": dem,
        "depth": depth,
        "terrain_depth": np.c_[dem, depth],
        "february": s[:, :7],
        "july": s[:, 7:14],
        "two_seasons": s,
        "map_satellite": np.c_[dem, s],
        "map_satellite_depth": np.c_[dem, s, depth],
    }
    g = squares(xy, 20000)
    results = []
    for tag, k in [
        ("maysan", np.ones(len(d), bool)),
        ("maysan_unflagged", d.QC_flags.isna().to_numpy()),
    ]:
        o = evaluate(
            tag,
            (rate[k] <= 2000).astype(float),
            rate[k],
            g[k],
            xy[k],
            2000,
            {name: x[k] for name, x in inputs.items()},
            "nearby_5",
        )
        o["audit"] = {
            "original": 125,
            "unique": len(d),
            "passes": int((rate[k] <= 2000).sum()),
            "both_seasons": int(np.isfinite(s[k]).all(axis=1).sum()),
            "units": "mg/L",
        }
        results.append(o)
    return results


def ca_xy(d):
    return d[["X_UTM11N_m", "Y_UTM11N_m"]].to_numpy()


def california(dest=OUT):
    old = pd.read_csv(CACHE / "lost.csv")
    new = pd.read_csv(CACHE / "cal.csv")
    wells = caldata()
    xy = ca_xy(wells)
    dem = terrain(xy, 26911)
    depth = wells[["TOP_m", "BOP_m"]].values
    flow = wells.TDS_mg_L.values
    g = squares(xy, 5000)
    geo = evaluate(
        "california",
        (flow <= 2000).astype(float),
        flow,
        g,
        xy,
        500,
        {"terrain": dem, "depth": depth, "terrain_depth": np.c_[dem, depth]},
        "nearby_5",
        dest=dest,
    )
    linked = sections(wells)
    idx, lines, dist, mats = map(np.asarray, zip(*linked))
    ai = reader("vision", dest).loc[idx.astype(str)].values / 100.0
    # Same information as the card: quantized values, screen row is always the third.
    cells = np.where(mats >= 0, mats, np.nan)
    core = cells[:, 2, 3]
    el = np.c_[cells.reshape(len(idx), -1), core, np.nanmedian(cells[:, 2], axis=1)]
    land = np.c_[dem[idx], depth[idx]]
    rules = {"reader": ai, "centre_rule": core}
    data = {
        "land_depth": land,
        "electrical": el,
        "electrical_reader": np.c_[el, ai],
        "land_depth_electrical": np.c_[land, el],
        "land_depth_electrical_reader": np.c_[land, el, ai],
    }
    # Constant model outputs contribute no information. Keep the combined
    # estimator identical to its base when there is no variation in the reader.
    # Otherwise changing the width alone changes the feature subsampling RNG.
    if np.unique(ai).size == 1:
        data["electrical_reader"] = data["electrical"]
        data["land_depth_electrical_reader"] = data["land_depth_electrical"]
    y = flow[idx]
    e = evaluate(
        "california_em",
        (y <= 2000).astype(float),
        y,
        g[idx],
        xy[idx],
        500,
        data,
        "land_depth",
        lines,
        rules,
        ["centre_rule"],
        dest=dest,
    )
    e["audit"] = {
        "new_records": len(new),
        "via_earlier": int(new.DR_Source.str.endswith("P90SWJAV").sum()),
        "same_name": len(set(new.WellName) & set(old.WellName)),
        "earlier": len(old),
        "reported": int(old.TDSType.eq(1).sum()),
        "unique": len(wells),
        "matches": len(linked),
        "max_distance_m": float(dist.max()),
        "median_distance_m": float(np.median(dist)),
        "after_2016": int((wells.SampleYear.values[idx] > 2016).sum()),
        "lines": len(set(lines)),
        "reader_unique": len(set(ai)),
        "passing": int((y <= 2000).sum()),
        "units": "mg/L",
    }
    return geo, e


def transfer():
    # Fixed CA -> Iraq map test. No Iraq labels used for fitting or calibration.
    # The elevation-only rank is the low-cost comparator. Also report the training rate.
    d, xy, dem, _ = iraq_inputs()
    w = caldata()
    x = terrain(ca_xy(w), 26911)
    y = w.TDS_mg_L.values
    scores = estimate(x, dem, (y <= 2000).astype(float))
    estimates = np.expm1(estimate(x, dem, np.log1p(y)))
    preds = {
        "terrain": np.c_[scores, estimates],
        "higher_elevation": np.c_[dem[:, 0], np.full(len(d), np.nan)],
        "training_rate": np.tile([(y <= 2000).mean(), np.median(y)], (len(d), 1)),
    }
    frozen = pd.DataFrame({"terrain": scores, "tds": estimates, "higher_elevation": dem[:, 0]})
    p = OUT / "transfer_predictions.csv"
    serialized = frozen.to_csv(index=False, float_format="%.12g")
    if p.exists() and p.read_text() != serialized:
        raise ValueError("External predictions changed. Reconcile version before replacing.")
    p.write_text(serialized)
    actual = d.TDS_mg_L.values
    result, raw = summary(
        (actual <= 2000).astype(float),
        actual,
        preds,
        squares(xy, 20000),
        np.full(len(d), -1),
        "higher_elevation",
        ["higher_elevation"],
    )
    raw.to_csv(OUT / "transfer.csv", index=False, float_format="%.12g")
    result["audit"] = {
        "training": len(w),
        "test": len(d),
        "predictions": digest(p),
        "outside_elevation": int(((dem[:, 0] < x[:, 0].min()) | (dem[:, 0] > x[:, 0].max())).sum()),
    }
    return result
