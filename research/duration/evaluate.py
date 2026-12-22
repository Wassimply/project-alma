"""Paired held-out evaluation. No API calls."""

from build import OUT, groups, folds, AREAS, SECONDS
from catalog import CACHE
from extra import C
from scipy.spatial.distance import cdist
from pyproj import Transformer
import json
import numpy as np
from scipy.stats import rankdata
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import pandas as pd


def measure(parts):
    rng = np.random.default_rng(327)
    null = np.zeros(20000)
    total = 0
    hits = 0.0
    per_fold = []
    for y, p in parts:
        i, j = np.triu_indices(len(y), 1)
        keep = y[i] != y[j]
        i, j = i[keep], j[keep]
        total += len(i)

        def count(x):
            return (
                (1 + np.sign(y[i] - y[j]) * np.sign(x[..., i] - x[..., j])) / 2
            ).sum(axis=-1)

        credit = count(p)
        hits += credit
        per_fold.append([float(credit), len(i)])
        null += count(rng.permuted(np.tile(p, (len(null), 1)), axis=1))
    return dict(
        pairs=total,
        credit=float(hits),
        concordance=round(float(hits / total), 5),
        random_ge=round(float((1 + (null >= hits).sum()) / (1 + len(null))), 5),
        fold_credit_pairs=per_fold,
    )


def neighbors(area, d):
    w = pd.read_csv(C / (area + "-wells.csv")).rename(
        columns={"yield_test_average_discharge": "gpm"}
    )
    w = w[w.gpm.ge(0)].drop_duplicates("dec_well_number", keep=False)
    tr = Transformer.from_crs(
        4326, 32617 if area == "spring" else 32618, always_xy=True
    )
    r = cdist(d[["x", "y"]], np.array(tr.transform(w.longitude, w.latitude)).T)
    keep = r.min(0) > 1250
    p = np.log1p(w.gpm.to_numpy()[keep])[r[:, keep].argsort(axis=1)[:, :20]].mean(1)
    return dict(zip(d.index, p))


def report():
    data = dict(groups())
    labels = {k: v for d in data.values() for k, v in d.gpm.items()}
    manifest = folds()
    assert manifest == json.loads((CACHE / "folds.json").read_text())
    x = dict(np.load(CACHE / "features.npz"))
    summary = {}
    tokens = 0
    for area in AREAS:
        pred = {}
        d = data[area]
        control = neighbors(area, d)
        for f in range(3):
            tag = area + str(f)
            g = manifest[tag]
            q = g["test"]
            y = np.array([labels[s] for s in q])

            def add(key, p):
                pred.setdefault(key, []).append((y, p))

            add("neighbors", np.array([control[s] for s in q]))
            for origin in ["local", "remote"]:
                train = g[origin]
                for seconds in SECONDS:
                    name = f"{origin}_{seconds}"
                    features = np.array([x[f"{s}_{seconds}"] for s in train + q])
                    reg = make_pipeline(StandardScaler(), Ridge(alpha=10))
                    reg.fit(
                        features[: len(train)], np.log1p([labels[s] for s in train])
                    )
                    add("ridge_" + name, reg.predict(features[len(train) :]))
                    ranks = []
                    for rev in range(2):
                        path = OUT / f"{tag}_{name}_{rev}.json"
                        if not path.exists():
                            continue
                        r = json.loads(path.read_text())
                        assert r["model"] == "gpt-6.3-astra"
                        tokens += r["usage"]["total_tokens"]
                        a = np.array([r["predictions"][f"Q{i}"] for i in range(len(q))])
                        ranks.append(rankdata(a[::-1] if rev else a))
                    if len(ranks) == 2:
                        add(name, np.mean(ranks, axis=0))
                        add(name + "_first", ranks[0])
                        add(name + "_reverse", ranks[1])
        summary[area] = {k: measure(v) for k, v in pred.items() if len(v) == 3}
        print(
            area,
            {
                k: v["concordance"]
                for k, v in summary[area].items()
                if not k.endswith(("first", "reverse"))
            },
        )
    if all(len(summary[k]) == 17 for k in AREAS):
        mean = {
            k: float(
                np.mean(
                    [summary[a][k]["credit"] / summary[a][k]["pairs"] for a in AREAS]
                )
            )
            for k in summary[AREAS[0]]
        }
        duration = mean["local_1740"] - mean["local_250"]
        origin = mean["local_1740"] - mean["remote_1740"]
        passed = min(duration, origin) >= 0.05 and all(
            summary[a]["local_1740"]["concordance"] > 0.5 for a in AREAS
        )
        result = dict(
            by_area=summary,
            equal_weight=mean,
            duration_gain=duration,
            local_gain=origin,
            threshold_met=passed,
            total_tokens=tokens,
        )
        (OUT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
        print("duration, local, criterion", duration, origin, passed)
    else:
        print("Incomplete. No full summary generated.")


if __name__ == "__main__":
    report()
