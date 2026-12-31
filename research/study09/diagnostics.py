"""Post-score sensitivity. Never select or refit primary models using these checks."""

import json

import numpy as np
from evaluation import score_all, shortlist
from malawi_earth import GEO, OUT, RAIN_COLS, SAT, dump, labels, load
from pilots import learn
from scipy.spatial.distance import cdist
from scipy.stats import hypergeom


def compare(y, g, tie, methods):
    # Same choice year only. Distinct pairs that share a site are dependent.
    stats = {}
    for k, s in methods.items():
        x = np.asarray(s)
        chosen = shortlist(x, g, tie)
        yearly = {}
        points = 0
        count = 0
        for yr in np.unique(g):
            m = g == yr
            delta = x[m & (y == 1), None] - x[m & (y == 0)][None, :]
            pts = float((delta > 0).sum() + 0.5 * (delta == 0).sum())
            points += pts
            count += delta.size
            yearly[str(yr)] = dict(
                hits=int(np.nansum(y[m & chosen])),
                quota=int((m & chosen).sum()),
                pairs=delta.size,
                credit=pts,
            )
        stats[k] = dict(
            by_year=yearly,
            pairs=count,
            credit=points,
            ordering=points / count if count else None,
        )
    return stats


def tail(y, g, picks):
    # Conditional on observed binary counts by group, draw uniformly without replacement.
    if not np.isfinite(y).all():
        return None
    pmf = np.ones(1)
    for a in np.unique(g):
        m = g == a
        k = int((picks & m).sum())
        pmf = np.convolve(
            pmf, hypergeom.pmf(np.arange(k + 1), m.sum(), int(y[m].sum()), k)
        )
    assert np.isclose(pmf.sum(), 1)
    return float(pmf[int(y[picks].sum()) :].sum())


def reverse():
    d = load()[0]
    tr = d[(d.year == 2020) & (d.area != "central")]
    te = d[(d.year == 2021) & (d.area == "central")]
    m = cdist(tr[["x", "y"]], te[["x", "y"]]).min()
    assert m > 1000 and tr.year.max() < te.year.min()
    cols = GEO + SAT + RAIN_COLS
    scores = {"relief": -te.relief450.values}
    for name, features in [("terrain", GEO), ("all", cols), ("logistic", cols)]:
        scores[name] = learn(
            tr[features], te[features], labels(tr.index), lr=name == "logistic"
        )
    y = labels(te.index)
    results = score_all(
        scores, y, np.zeros(len(te)), "relief", {"terrain", "all", "logistic"}
    )
    return dict(
        training=int(np.isfinite(labels(tr.index)).sum()),
        separation_m=round(m),
        candidates=len(te),
        missing=results["missing"],
        confirmed=results["confirmed"],
        uniform=results["uniform_expected_confirmed"],
        methods={
            k: {
                key: v[key]
                for key in ("confirmed", "picks", "unresolved", "tie_range", "auc")
            }
            for k, v in results["methods"].items()
        },
    )


def main():
    results = json.loads((OUT / "pilots.json").read_text())
    final = {
        "status": "Descriptive checks added after reviewing initial results. No new model selection or paid calls."
    }
    for pilot in ["malawi", "electrical"]:
        rec = json.loads((OUT / (pilot + "_lock.json")).read_text())
        y = np.asarray(results[pilot]["outcomes"], float)
        g = np.asarray(rec["groups"])
        stats = compare(y, g, rec["tie"], rec["methods"])
        for k, row in stats.items():
            q = shortlist(rec["methods"][k], g, rec["tie"])
            row["uniform_same_or_more"] = tail(y, g, q)
        final[pilot] = stats
    final["reverse_malawi"] = reverse()
    dump(OUT / "diagnostics.json", final)
    print(final["reverse_malawi"])
    for k in ("external_logistic", "local_logistic", "external_astra", "local_astra"):
        print(k, final["malawi"][k])


if __name__ == "__main__":
    main()
