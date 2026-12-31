"""District-held-out ranks, fixed-output resampling and reader audit."""

import json
import subprocess

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import rankdata
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from .common import HERE, OUT, SEED, B, cells, digest, write, xy
from .ghana import inputs, tables

DISTRICTS = ["Garu Tempane", "Bawku West"]


def fit(x, y, train, test):
    scaler = StandardScaler().fit(x[train])
    model = Ridge(alpha=10).fit(scaler.transform(x[train]), np.log(y[train]))
    return model.predict(scaler.transform(x[test]))


def transfer(x, y, g):
    scores = np.full(len(y), np.nan)
    for i in np.unique(g):
        scores[g == i] = fit(x, y, g != i, g == i)
    assert np.isfinite(scores).all()
    return scores


def local(x, y, g, points):
    scores = np.full(len(y), np.nan)
    sizes = []
    blocks = cells(points, 5000)
    for i in np.unique(g):
        for j in np.unique(blocks[g == i]):
            test = (g == i) & (blocks == j)
            train = (g == i) & ~test & (cKDTree(points[test]).query(points)[0] >= 1000)
            assert train.sum() >= 2
            sizes.append(int(train.sum()))
            scores[test] = fit(x, y, train, test)
    assert np.isfinite(scores).all()
    return scores, dict(blocks=len(sizes), smallest_training_set=min(sizes))


def concord(y, p):
    a, b = np.triu_indices(y.shape[-1], 1)
    true = np.sign(y[..., a] - y[..., b])
    score = np.sign(p[..., a] - p[..., b])
    return 0.5 + 0.5 * (true * score).sum(axis=-1) / np.maximum(
        1, (true != 0).sum(axis=-1)
    )


def metrics(y, p):
    a, b = np.triu_indices(len(y), 1)
    k = (len(y) + 3) // 4
    idx = np.argsort(-p, kind="stable")[:k]
    return dict(
        concordance=concord(y, p),
        unequal_pairs=int((y[a] != y[b]).sum()),
        tied_scores=int(((y[a] != y[b]) & (p[a] == p[b])).sum()),
        slots=k,
        cutoffs_lpm={
            key: dict(
                eligible_hits=int((y >= t).sum()),
                hits=int((y[idx] >= t).sum()),
                expected_hits=k * np.mean(y >= t),
            )
            for key, t in [("1m3h", 1000 / 60), ("60", 60), ("120", 120)]
        },
    )


def reader(mode, y):
    subprocess.run(
        ["node", str(HERE / "astra.mjs"), mode, "--verify"],
        check=True,
        capture_output=True,
    )
    obj = json.loads((OUT / ("astra_" + mode + ".json")).read_text())
    answers = [r["answer"] for r in obj["rows"]]
    assert len(answers) == len(y)
    p = np.zeros(len(y))
    p[np.random.default_rng(SEED).permutation(len(y))] = [
        a["p"] if a["valid"] else 0.5 for a in answers
    ]
    return p, dict(
        valid=sum(a["valid"] for a in answers),
        model=sorted(set(r["model"] for r in obj["rows"])),
        usage=obj["usage"],
        brier=np.mean((p - (y >= 60)) ** 2),
    )


def analyse(g, y, methods, bootstrap=False):
    by_area = {}
    draws = {k: [] for k in methods}
    null = []
    rng = np.random.default_rng(SEED)
    for i, name in enumerate(DISTRICTS):
        idx = g == i
        v = y[idx]
        by_area[name] = dict(
            n=len(v), scores={k: metrics(v, p[idx]) for k, p in methods.items()}
        )
        if bootstrap:
            samples = rng.integers(len(v), size=(B, len(v)))
            for key, score in methods.items():
                draws[key].append(concord(v[samples], score[idx][samples]))
            null.append(
                concord(
                    rng.permuted(np.tile(v, (B, 1)), axis=1),
                    methods["resistivity"][idx],
                )
            )
    macro = {
        k: np.mean([d["scores"][k]["concordance"] for d in by_area.values()])
        for k in methods
    }
    out = dict(districts=by_area, macro=macro)
    if bootstrap:
        fixed = {k: np.mean(v, axis=0) for k, v in draws.items()}
        out["site_intervals"] = {
            k: np.percentile(v, [2.5, 97.5]) for k, v in fixed.items()
        }
        out["contrasts"] = {}
        for a, b in [
            ("combined", "map"),
            ("hybrid", "numeric"),
            ("numeric", "resistivity"),
            ("profile", "resistivity"),
            ("combined", "numeric"),
            ("landscape", "profile"),
            ("resistivity", "map"),
        ]:
            out["contrasts"][a + "_minus_" + b] = dict(
                delta=macro[a] - macro[b],
                interval=np.percentile(fixed[a] - fixed[b], [2.5, 97.5]),
            )
        out["one_sided_permutation_p_rule"] = (
            1 + np.sum(np.mean(null, axis=0) >= macro["resistivity"])
        ) / (B + 1)
    return out


def numeric(g, y, e):
    return {"resistivity": -e[:, 1], "numeric": transfer(np.log(e), y, g)}


def run():
    g, idx, loc, maps, e, y = inputs()
    design = {"map": maps, "numeric": np.log(e), "combined": np.c_[maps, np.log(e)]}
    methods = numeric(g, y, e)
    methods.update({k: transfer(x, y, g) for k, x in design.items()})
    rng = np.random.default_rng(SEED)
    shuffled = e.copy()
    for i in np.unique(g):
        shuffled[g == i] = rng.permutation(e[g == i])
    methods["scrambled"] = transfer(np.c_[maps, np.log(shuffled)], y, g)
    readers = {}
    for mode in ("profile", "landscape"):
        methods[mode], readers[mode] = reader(mode, y)
    methods["hybrid"] = np.zeros(len(y))
    for k in np.unique(g):
        sub = g == k
        methods["hybrid"][sub] = (
            np.mean([rankdata(methods[n][sub]) for n in ("numeric", "profile")], axis=0)
            / sub.sum()
        )
    result = dict(
        protocol=digest(HERE / "PROTOCOL.md"),
        table_rows=49,
        primary=len(y),
        readers=readers,
        transfer=analyse(g, y, methods, True),
    )
    locals_ = {"resistivity": methods["resistivity"]}
    for k, x in design.items():
        locals_[k], folds = local(x, y, g, xy(loc, 32630))
    result["local"] = dict(**analyse(g, y, locals_), **folds)
    # Ambiguous repeated VES peg NYB-C30 appears twice in A. Exclude both and refit.
    mask = ~((g == 0) & np.isin(idx, [6, 11]))
    f = {k: transfer(x[mask], y[mask], g[mask]) for k, x in design.items()}
    f["resistivity"] = -e[mask, 1]
    result["distinct_pegs"] = analyse(g[mask], y[mask], f)
    data = tables()
    ga = np.array([r[0] for r in data])
    ya = np.array([r[5] for r in data])
    ea = np.array([r[6:] for r in data])
    result["all_rows_electrical"] = analyse(ga, ya, numeric(ga, ya, ea))
    write(OUT / "ghana.json", result)
    for key in ["transfer", "local", "distinct_pegs", "all_rows_electrical"]:
        print(key, {k: round(v, 3) for k, v in result[key]["macro"].items()})
    for area, d in result["transfer"]["districts"].items():
        print(
            area,
            {
                k: (round(v["concordance"], 3), v["cutoffs_lpm"]["60"]["hits"])
                for k, v in d["scores"].items()
            },
        )
    print(result["transfer"]["contrasts"])


if __name__ == "__main__":
    run()
