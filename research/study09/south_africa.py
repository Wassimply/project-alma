"""Study 09A. Small retrospective pilot on DWS South African drilling reports.

See south_africa.md for protocol, sources and reproduction. No network calls.
python research/study09/south_africa.py --verify needs only the published outputs.
"""

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist
from scipy.stats import hypergeom
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/study09/south_africa"
OUT = ROOT / "results/groundwater/study09"
NOTE = Path(__file__).with_suffix(".md")
DEST = OUT / "south_africa.json"
PICKS = OUT / "south_africa_picks.csv"
HASH = {
    "drilling.tsv": "0afa546d841d750a174e78a16f0e77e59d04f358096f3bf5c8fb4040853aed07",
    "S30E031.hgt.gz": "a6d21a5a6f36edbef771b67c338f7e55d350dbbd6cc5013e890ff2d2169c01de",
    "S33E026.hgt.gz": "7e0368843844f0a9636151832553f610ec3cff548a4d710f0d76985e33f91146",
}
TILES = {
    k: f"https://s3.amazonaws.com/elevation-tiles-prod/skadi/{k[:3]}/{k}"
    for k in HASH
    if k.endswith(".gz")
}
PAPERS = [
    "https://www.dws.gov.za/ghreport/reports/2.2%282747%29.pdf#page=24",
    "https://www.dws.gov.za/ghreport/reports/2.2%281272%29.pdf#page=18",
]
SEED = 902010
CUT = "2010-04-01"
GAP_M = 200
TARGETS = ["airlift_positive", "strike_by_reached_depth"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outcomes(df):
    air = df.airlift_lps
    strike = df.strike.astype(bool)
    dry = df.explicit_dry.astype(bool)
    if (strike & dry).any() or (dry & air.gt(0)).any():
        raise ValueError("Conflicting records need adjudication")
    present = np.where(strike, 1.0, np.where(dry, 0.0, np.nan))
    return pd.DataFrame(
        {
            TARGETS[0]: np.where(air.isna(), np.nan, air.gt(0).astype(float)),
            TARGETS[1]: present,
        },
        index=df.index,
    )


def counts(y):
    return {
        "positive": int(y.eq(1).sum()),
        "negative": int(y.eq(0).sum()),
        "unresolved": int(y.isna().sum()),
    }


def features(df):
    """Study 08 elevation and relief descriptor order, with southern hemisphere tiles."""
    matrices = {}
    result = []
    for lon, lat in df[["lon", "lat"]].to_numpy():
        west, south = math.floor(lon), math.floor(lat)
        key = f"S{abs(south):02d}E{west:03d}.hgt.gz"
        if key not in TILES:
            raise ValueError("Unexpected terrain coverage")
        if key not in matrices:
            with gzip.open(CACHE / key, "rb") as f:
                matrices[key] = np.frombuffer(f.read(), dtype=">i2").reshape(3601, 3601)
        tile = matrices[key]
        r, c = round((south + 1 - lat) * 3600), round((lon - west) * 3600)
        if min(r, c, 3600 - r, 3600 - c) < 150 or tile[r, c] < -32000:
            raise ValueError("Incomplete neighbourhood")
        z = float(tile[r, c])
        values = [z]
        for radius in (4, 15, 50, 150):
            v = tile[r - radius : r + radius + 1, c - radius : c + radius + 1]
            v = v[v > -32000].astype(float)
            values.extend([v.mean(), v.std(), z - v.mean(), z - v.min(), v.max() - z])
        result.append(values)
    return pd.DataFrame(result, index=df.index)


def group_sites(sites):
    """Link repeated traverses or nearby points before any time split."""
    s = sites.copy()
    zones = np.floor((s.lon + 180) / 6).astype(int) + 1
    for zone in zones.unique():
        q = zones == zone
        xy = Transformer.from_crs(4326, 32700 + zone, always_xy=True).transform(
            s.loc[q, "lon"].to_numpy(), s.loc[q, "lat"].to_numpy()
        )
        s.loc[q, ["x", "y"]] = np.column_stack(xy)
    distance = s.groupby("town")[["x", "y"]].transform("median") - s[["x", "y"]]
    s = s[np.linalg.norm(distance.values, axis=1) <= 10000].copy()
    same_town = np.equal.outer(s.town.values, s.town.values)
    close = cdist(s[["x", "y"]], s[["x", "y"]]) <= GAP_M
    same_line = np.equal.outer(s.group.values, s.group.values)
    s["cluster"] = connected_components(
        same_town & (close | same_line), directed=False
    )[1]
    return s


def support_ids(sites, query_ids, y):
    q = sites.loc[query_ids]
    if q.town.nunique() != 1 or q.date.min() < CUT:
        raise ValueError("Unexpected target cohort")
    past = sites[sites.town.eq(q.town.iloc[0]) & sites.date.lt(CUT)]
    past = past[~past.cluster.isin(q.cluster)]
    # Resolve availability only after filtering out every future or linked attempt.
    past = past[y.loc[past.index].notna()]
    chosen = (
        past.sort_values("date", ascending=False, kind="stable")
        .drop_duplicates("cluster")
        .head(5)
    )
    if len(chosen) < 5:
        return chosen.index, None
    distance = cdist(chosen[["x", "y"]], q[["x", "y"]])
    if distance.min() <= GAP_M or chosen.date.max() >= q.date.min():
        raise ValueError("Local support contaminates the later window")
    return chosen.index, distance


def estimate(x, y, train, query):
    """Use only outcomes on the supplied training rows."""
    if set(train) & set(query):
        raise ValueError("Shared train and test locations")
    observed = y.loc[train].dropna()
    t = x.loc[observed.index].values
    q = x.loc[query].values
    if observed.nunique() != 2:
        raise ValueError("Two classes required in development")
    logistic = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    forest = ExtraTreesRegressor(
        n_estimators=192, min_samples_leaf=3, max_features=0.8, random_state=SEED
    )
    return {
        "logistic": logistic.fit(t, observed).predict_proba(q)[:, 1],
        "trees": forest.fit(t, observed).predict(q),
    }


def predictions(sites, labels, x):
    """Freeze rankings before the final join. Source audit was unblinded."""
    training = sites.index[sites.town.eq("Mapumulo")]
    if (
        sites.loc[training, "date"].max()
        >= sites.loc[~sites.town.eq("Mapumulo"), "date"].min()
    ):
        raise ValueError("Temporal separation failed")
    tie = pd.Series(
        np.random.default_rng(SEED).permutation(len(sites)), index=sites.index
    )
    records, locality = [], {}
    for town in ["Bedford", "Adelaide"]:
        town_sites = sites[sites.town == town]
        for scenario, cohort in [
            ("all", town_sites),
            (
                "first_per_cluster",
                town_sites.sort_values("date", kind="stable").drop_duplicates(
                    "cluster"
                ),
            ),
            ("april", town_sites[town_sites.date >= CUT]),
        ]:
            if len(cohort) < 4:
                continue
            q = cohort.index
            for endpoint in TARGETS:
                y = labels[endpoint]
                scores = {
                    "seeded_random": np.zeros(len(q)),
                    "lower_than_surroundings": -x.loc[q, 8].values,
                    **estimate(x, y, training, q),
                }
                if scenario == "april":
                    support, dist = support_ids(sites, q, y)
                    locality[f"{town}_{endpoint}"] = {
                        "available_up_to_five": len(support),
                        "eligible": dist is not None,
                        "earliest_query_gap_days": None
                        if dist is None
                        else int(
                            (
                                pd.to_datetime(cohort.date.min())
                                - pd.to_datetime(sites.loc[support].date.max())
                            ).days
                        ),
                        "minimum_gap_m": None
                        if dist is None
                        else round(float(dist.min()), 1),
                    }
                    if dist is not None:
                        local = estimate(x, y, training.append(support), q)
                        scores.update(
                            {f"{name}_local": val for name, val in local.items()}
                        )
                        weights = 1 / dist
                        scores["local_distance"] = (
                            y.loc[support].values @ weights / weights.sum(axis=0)
                        )
                for name, score in scores.items():
                    if not np.isfinite(score).all():
                        raise ValueError("Invalid scores")
                    selected = np.zeros(len(q), dtype=int)
                    selected[
                        np.lexsort((tie.loc[q].values, -score))[: math.ceil(len(q) / 4)]
                    ] = 1
                    for i, pick in zip(q, selected):
                        records.append(
                            (
                                scenario,
                                town,
                                endpoint,
                                name,
                                i,
                                int(pick),
                                int(np.ptp(score) < 1e-12),
                            )
                        )
    return pd.DataFrame(
        records,
        columns=["scenario", "town", "outcome", "method", "key", "pick", "constant"],
    ), locality


def compare(y, pick, reference):
    """Unknown shared outcomes cancel. Bounds reflect unresolved nonshared picks."""
    y = np.asarray(y, dtype=float)
    pick, reference = np.asarray(pick, dtype=int), np.asarray(reference, dtype=int)
    k = int(pick.sum())
    if not k or k != reference.sum():
        raise ValueError("Unequal quotas")
    delta = pick - reference
    d = int(np.nansum(delta * y))
    unknown = delta[np.isnan(y)]
    return {
        "quota": k,
        "confirmed": int(np.nansum(y * pick)),
        "unknown_selected": int(np.isnan(y[pick == 1]).sum()),
        "overlap_with_terrain": int((pick * reference).sum()),
        "additional_confirmed": d,
        "gain_per_100_bounds": [
            round(100 * (d - int((unknown < 0).sum())) / k, 4),
            round(100 * (d + int((unknown > 0).sum())) / k, 4),
        ],
    }


def summaries(private):
    rows = []
    for (scenario, town, outcome), subset in private.groupby(
        ["scenario", "town", "outcome"]
    ):
        baseline = subset[subset.method.eq("lower_than_surroundings")].set_index("key")
        for method, estimates in subset.groupby("method"):
            estimates = estimates.set_index("key").loc[baseline.index]
            result = compare(estimates.observed, estimates.pick, baseline.pick)
            rows.append(
                {
                    "scenario": scenario,
                    "town": town,
                    "outcome": outcome,
                    "method": method,
                    "candidates": len(estimates),
                    "constant_scores": bool(estimates.constant.iloc[0]),
                    **result,
                }
            )
    return rows


def audit_counts(labels, raw, sites):
    return {
        town: {
            "reported": len(rows),
            "within_town": int(rows.index.isin(sites.index).sum()),
            "counts_reported": {k: counts(labels.loc[rows.index, k]) for k in TARGETS},
            "counts_geolocated": {
                k: counts(labels.loc[rows.index.intersection(sites.index), k])
                for k in TARGETS
            },
        }
        for town, rows in raw.groupby("town")
    }


def random_reference(inventory, results):
    """Post hoc context for one seeded draw. Exact uniform top-quarter selection by town."""
    pmf = np.array([1.0])
    total = 0
    for row in results:
        if (
            row["scenario"] != "all"
            or row["outcome"] != TARGETS[0]
            or row["method"] != "logistic"
        ):
            continue
        counts_ = inventory[row["town"]]["counts_geolocated"][TARGETS[0]]
        if (
            counts_["unresolved"]
            or counts_["positive"] + counts_["negative"] != row["candidates"]
        ):
            raise ValueError("Complete proxy labels needed for exact uniform reference")
        k = row["quota"]
        pmf = np.convolve(
            pmf,
            hypergeom.pmf(np.arange(k + 1), row["candidates"], counts_["positive"], k),
        )
        total += row["confirmed"]
    if not np.isclose(pmf.sum(), 1):
        raise ValueError("Invalid reference distribution")
    return {
        "scope": "Post hoc exact random selection, all eligible attempts, positive airlift only",
        "expected_count": round(float(np.dot(np.arange(len(pmf)), pmf)), 6),
        "logistic_count": total,
        "chance_of_at_least_logistic_count": round(float(pmf[total:].sum()), 6),
        "pmf_by_count": [round(float(v), 8) for v in pmf],
    }


def main():
    for name, expected in HASH.items():
        if sha(CACHE / name) != expected:
            raise ValueError(f"Source changed: {name}")
    raw = pd.read_table(CACHE / "drilling.tsv")
    if len(raw) != 36 or raw.source_key.duplicated().any():
        raise ValueError("Inventory differs from report")
    labels = outcomes(raw)
    sites = group_sites(raw[["town", "date", "group", "lon", "lat"]])
    x = features(sites)
    rankings, locality = predictions(sites, labels, x)
    ranked = CACHE / "frozen.csv"
    data = rankings.to_csv(index=False)
    if ranked.exists() and ranked.read_text() != data:
        raise ValueError(
            "Ranking changed. Retain the original and version the amendment separately."
        )
    if not ranked.exists():
        ranked.write_text(data)
    frozen = pd.read_csv(ranked)
    frozen["observed"] = [
        labels.at[i, endpoint] for i, endpoint in zip(frozen.key, frozen.outcome)
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    # Store only method counts and anonymous comparison patterns for reproducibility.
    audit = frozen.copy()
    mask = audit.method.eq("lower_than_surroundings")
    index = ["scenario", "town", "outcome", "key"]
    ref = audit[mask].set_index(index).pick
    audit = audit.join(ref.rename("reference"), on=index)
    audit = (
        audit.groupby(
            [
                "scenario",
                "town",
                "outcome",
                "method",
                "constant",
                "pick",
                "reference",
                "observed",
            ],
            dropna=False,
        )
        .size()
        .rename("n")
        .reset_index()
    )
    audit.to_csv(PICKS, index=False, na_rep="unresolved", float_format="%.0f")
    result = {
        "status": "Exploratory transfer only. No known planned-depth outcomes. No formal advancement.",
        "test_campaigns": 1,
        "training_campaigns": 1,
        "distance_rule_m": GAP_M,
        "sources": {
            "reports": PAPERS,
            "terrain": list(TILES.values()),
            "input_sha256": HASH,
            "report_hash_scope": "Normalized private transcription only. PDF origin returned 403.",
            "protocol_sha256": sha(NOTE),
            "script_sha256": sha(Path(__file__)),
            "ranking_sha256": sha(ranked),
            "audit_sha256": sha(PICKS),
        },
        "inventory": audit_counts(labels, raw, sites),
        "local_examples": locality,
        "results": summaries(frozen),
    }
    result["uniform_reference"] = random_reference(
        result["inventory"], result["results"]
    )
    DEST.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    verify()


def verify():
    r = json.loads(DEST.read_text())
    for file, name in [
        (NOTE, "protocol_sha256"),
        (PICKS, "audit_sha256"),
        (Path(__file__), "script_sha256"),
    ]:
        if sha(file) != r["sources"][name]:
            raise ValueError(f"Changed file: {file.name}")
    df = pd.read_csv(PICKS, na_values=["unresolved"])
    keys = ["scenario", "town", "outcome", "method"]
    rows = {tuple(row[k] for k in keys): row for row in r["results"]}
    for idx, g in df.groupby(keys):
        d = g.loc[g.index.repeat(g.n)]
        res = compare(d.observed, d.pick, d.reference)
        row = rows.pop(idx)
        if (
            len(d) != row["candidates"]
            or res["quota"] != math.ceil(len(d) / 4)
            or any(row[k] != v for k, v in res.items())
        ):
            raise ValueError(f"Invalid summary {idx}")
    if rows:
        raise ValueError("Missing aggregates")
    if r["uniform_reference"] != random_reference(r["inventory"], r["results"]):
        raise ValueError("Uniform comparison changed")
    print(
        f"Verified {len(r['results'])} South African comparisons from anonymous counts"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--verify", action="store_true", help="Recheck published outputs offline"
    )
    if cli.parse_args().verify:
        verify()
    else:
        main()
