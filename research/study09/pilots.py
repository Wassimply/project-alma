"""Frozen map and electrical pilots. Build anonymous predictions before scored outcomes."""

import json
import subprocess
import sys

import numpy as np
import pandas as pd
from evaluation import SEED, power_table, score_all
from malawi_earth import CACHE, GEO, HERE, OUT, RAIN_COLS, SAT, dump, labels, load, sha
from reader import CACHE as PRIVATE
from reader import bag
from scipy.spatial.distance import cdist
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def read_astra(arm):
    subprocess.run(
        ["node", str(HERE / "astra.mjs"), arm, "--verify", "--audit"],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    saved = json.loads((OUT / ("astra_" + arm + ".json")).read_text())
    return np.array(
        [
            row["answer"]["p"] if row["answer"]["valid"] else np.nan
            for row in saved["rows"]
        ]
    )


def learn(train, test, y, lr=False):
    train, test = np.asarray(train, float), np.asarray(test, float)
    known = np.isfinite(y)
    train, y = train[known], y[known]
    if len(np.unique(y)) != 2:
        raise ValueError("Need development examples from both classes")
    good = np.isfinite(train).any(axis=0)
    train, test = train[:, good], test[:, good]
    values = np.nanmedian(train, axis=0)

    def transform(x):
        return np.c_[np.where(np.isfinite(x), x, values), ~np.isfinite(x)]

    a, b = transform(train), transform(test)
    if lr:
        scale = StandardScaler().fit(a)
        return (
            LogisticRegression(alpha=1, max_iter=1500)
            .fit(scale.transform(a), y)
            .predict_proba(scale.transform(b))[:, 1]
        )
    return (
        ExtraTreesRegressor(
            n_estimators=192,
            min_samples_leaf=3,
            max_features=0.8,
            random_state=SEED,
            n_jobs=1,
        )
        .fit(a, y)
        .predict(b)
    )


def save_lock(pilot, groups, method, training, reader):
    contents = dict(
        groups=np.asarray(groups).tolist(),
        methods={k: np.asarray(v).tolist() for k, v in method.items()},
        training=training,
        design=sha(HERE / "PROTOCOL.md"),
        astra=sha(OUT / ("astra_" + pilot + ".json")),
        reader_valid=int(np.isfinite(reader).sum()),
        reader_total=len(reader),
    )
    dest = PRIVATE / (pilot + "_lock.json")
    if dest.exists():
        assert json.loads(dest.read_text()) == contents, "Locked predictions differ"
    else:
        dump(dest, contents)
    return dest


def electrical_design():
    d = bag(["geol", "power", "magnitude", "east", "north"])
    held = d.geol.eq("VOLCANO-SEDIM. SCHISTS").values
    tr = ~held
    for fields in (["east", "north"], ["power", "magnitude"]):
        key = pd.MultiIndex.from_frame(d[fields])
        tr &= ~key.isin(key[held])
    return tr, held


def reported_flow(mask):
    values = bag(["flow"]).flow.to_numpy()[mask]
    if not np.isfinite(values).all():
        raise ValueError("Missing reported flow cannot be recoded negative")
    return (values > 1).astype(float)


def predict_electrical():
    d = bag(["power", "magnitude"])
    tr, held = electrical_design()
    a = read_astra("electrical")
    x = d[["power", "magnitude"]].values
    y = reported_flow(tr)
    e = learn(x[tr], x[held], y)
    v = np.where(np.isfinite(a), a, e)
    pred = {
        "product": x[held].prod(axis=1),
        "width": x[held, 0],
        "logistic": learn(x[tr], x[held], y, True),
        "tree": e,
        "astra": v,
        "hybrid": (e + v) / 2,
    }
    save_lock(
        "electrical",
        np.zeros(sum(held), int),
        pred,
        dict(other_rocks=int(tr.sum()), held=len(a)),
        a,
    )


def predict_maps():
    d, dev, support, te = load()
    assert (
        len(dev) == 27
        and set(dev.index).isdisjoint(te.index)
        and set(support.index).isdisjoint(te.index)
    )
    preds = {"relief": -te.relief450.values}
    a = read_astra("malawi")
    assert len(a) == 2 * len(te)
    stats = {}
    for i, setting in enumerate(["external", "local"]):
        train = dev if i == 0 else pd.concat([dev, support])
        assert train.date.max() < pd.Timestamp("2022-01-01")
        y = labels(train.index)
        known = np.isfinite(y)
        dist = cdist(te[["x", "y"]], train[["x", "y"]])[:, known]
        assert dist.min() > 1000
        stats[setting] = dict(
            n_train=int(known.sum()),
            candidates=len(train),
            min_distance_metres=round(float(dist.min())),
        )
        knn = np.argsort(dist, axis=1)[:, :5]
        w = 1 / np.take_along_axis(dist, knn, axis=1)
        preds[setting + "_neighbors"] = np.sum(y[known][knn] * w, axis=1) / w.sum(
            axis=1
        )
        all_inputs = GEO + SAT + RAIN_COLS
        for name, cols in [
            ("position", ["x", "y"]),
            ("terrain", GEO),
            ("satellite", GEO + SAT),
            ("rainfall", GEO + RAIN_COLS),
            ("all", all_inputs),
            ("logistic", all_inputs),
        ]:
            preds[setting + "_" + name] = learn(
                train[cols], te[cols], y, lr=name == "logistic"
            )
        tree = preds[setting + "_all"]
        v = a[i * len(te) : (i + 1) * len(te)]
        astra = np.where(np.isfinite(v), v, tree)
        preds[setting + "_astra"] = astra
        preds[setting + "_hybrid"] = (astra + tree) / 2
    save_lock("malawi", te.year.values, preds, stats, a)


def public_view(pilot, locked, y, scored):
    # Preserve source ordering privately. Release only tie-preserving ranks
    # for direct measurements. Reconstruct all selected sets from this view.
    import graphlib
    import hashlib

    from evaluation import shortlist
    from scipy.stats import rankdata

    assert (
        scored["prediction_sha256"]
        == dict(
            electrical="0be3e9e5b38c326b57dd420c582b3780587e70ee572f045f981b3a741fcb2633",
            malawi="d5b548d36bb375a66cc6b7538f22b021947cca1d99a532862b41eb48ad9a0d92",
        )[pilot]
    )
    n = len(y)
    g = np.asarray(locked["groups"])
    tie = np.random.default_rng(SEED).permutation(n)
    salt = (
        sha(CACHE / "features.csv") if pilot == "malawi" else sha(HERE / "PROTOCOL.md")
    )
    order = np.argsort(
        [hashlib.sha256(f"{salt}:{i}".encode()).hexdigest() for i in range(n)]
    )
    graph = graphlib.TopologicalSorter()
    for i in order:
        graph.add(i)
    methods = {}
    for key, scores in locked["methods"].items():
        x = np.asarray(scores)
        for group in np.unique(g):
            ix = np.flatnonzero(g == group)
            seq = ix[np.lexsort((tie[ix], x[ix]))]
            for a, b in zip(seq, seq[1:]):
                if x[a] == x[b]:
                    graph.add(b, a)
        if key in ("product", "width", "relief"):
            x = rankdata(x)
        methods[key] = x[order].tolist()
    priority = np.argsort(list(graph.static_order()))[order]
    for k, x in locked["methods"].items():
        assert np.array_equal(
            shortlist(x, g, tie)[order], shortlist(methods[k], g[order], priority)
        )
    pub = dict(
        locked,
        groups=g[order].tolist(),
        methods=methods,
        tie=priority.tolist(),
        private_lock_sha256=scored["prediction_sha256"],
    )
    dump(OUT / (pilot + "_lock.json"), pub)
    return [int(z) if np.isfinite(z) else None for z in y[order]]


def score():
    out = {}
    for pilot in ["electrical", "malawi"]:
        path = PRIVATE / (pilot + "_lock.json")
        locked = json.loads(path.read_text())
        assert locked["design"] == sha(HERE / "PROTOCOL.md") and locked["astra"] == sha(
            OUT / ("astra_" + pilot + ".json")
        )
        if pilot == "electrical":
            base = "product"
            y = reported_flow(electrical_design()[1])
        else:
            base = "relief"
            d, dev, support, te = load()
            y = labels(te.index)
        methods = locked["methods"]
        scored = score_all(
            methods,
            y,
            locked["groups"],
            base,
            set(methods) - {"product", "width", "relief"},
        )
        scored["prediction_sha256"] = sha(path)
        scored["usage"] = json.loads((OUT / ("astra_" + pilot + ".json")).read_text())[
            "usage"
        ]
        scored["reader_valid"] = locked["reader_valid"]
        scored["scope"] = "single-survey exploratory proxy"
        scored["outcomes"] = public_view(pilot, locked, y, scored)
        if pilot == "malawi":
            raw = pd.read_csv(CACHE / "drillingdata.csv")
            scored["audit"] = dict(
                n_raw=len(raw),
                one_missing_date=int(raw.date_of_drilling.isna().sum()),
                distinct_groups=len(d),
                support=len(support),
                scenes=len(json.loads((HERE / "scenes09.json").read_text())),
                clear_wet_dry=int(te[SAT].notna().all(axis=1).sum()),
                nonempty={
                    k: int(raw[k].count())
                    for k in (
                        "water_strike_in_miters",
                        "discharge_rate",
                        "discharge_rate_1",
                        "ec_ms_cm_1",
                        "ec_ms_cm_3",
                        "tds_mgl_1",
                        "tds_mg_l_2",
                    )
                },
            )
            scored["year_counts"] = {
                str(year): dict(
                    n=int(sum(te.year == year)),
                    known_positive=int(np.nansum(y[te.year == year])),
                )
                for year in te.year.unique()
            }
        out[pilot] = scored
        print(
            pilot,
            scored["n"],
            scored["confirmed"],
            scored["missing"],
            scored["reader_valid"],
        )
        for k, v in scored["methods"].items():
            print(
                k,
                v["confirmed"],
                v["picks"],
                v["tie_range"],
                round(v.get("auc", 0), 3),
                round(v.get("brier", 0), 3),
            )
    dump(OUT / "pilots.json", out)
    dump(
        OUT / "power.json",
        {"full_family": power_table(8), "single_test": power_table(1)},
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--predict"]:
        predict_maps()
        predict_electrical()
    elif sys.argv[1:] == ["--score"]:
        score()
    else:
        raise SystemExit("Choose --predict or --score")
