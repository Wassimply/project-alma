"""Shared out-of-area prediction and equal-quota selection. No test labels in fitting."""

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import rankdata
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GroupKFold

SEED = 82026


def squares(xy, width):
    return np.array([f"{a},{b}" for a, b in np.floor(xy / width).astype(int)])


def splits(groups, xy=None, gap=0, tracks=None):
    """Hold out whole groups, remove nearby training observations and shared survey lines."""
    groups = np.asarray(groups)
    for tr, te in GroupKFold(n_splits=min(6, len(np.unique(groups)))).split(groups, groups=groups):
        if xy is not None:
            tr = tr[cKDTree(xy[te]).query(xy[tr])[0] > gap]
        if tracks is not None:
            tr = tr[~np.isin(tracks[tr], tracks[te])]
        if not len(tr) or set(groups[tr]) & set(groups[te]):
            raise ValueError("No valid separated training data")
        yield tr, te


def estimate(train, test, target):
    """Fit one target at a time with training-only imputation."""
    x, y = np.asarray(train, float), np.asarray(test, float)
    ok = np.isfinite(x).any(axis=0)
    if not ok.any():
        raise ValueError("No predictors in training data")
    x, y = x[:, ok], y[:, ok]
    med = np.nanmedian(np.where(np.isfinite(x), x, np.nan), axis=0)
    x, y = [np.where(np.isfinite(v), v, med) for v in (x, y)]
    model = ExtraTreesRegressor(
        n_estimators=192, min_samples_leaf=3, max_features=0.8, n_jobs=1, random_state=SEED
    )
    return model.fit(x, target).predict(y)


def fit(groups, xy, gap, labels, quantity, features, tracks=None, rules=None):
    """Use separate trees for the two outcomes. Bin classification cannot see continuous targets."""
    n = len(groups)
    estimates = {}
    y = np.asarray(labels, float)
    val = np.asarray(quantity, float)
    fold = np.full(n, -1, int)
    checks = []
    for k, (tr, te) in enumerate(splits(groups, xy, gap, tracks)):
        fold[te] = k
        tr = tr[np.isfinite(y[tr])]
        assert len(tr) > 5
        checks.append(
            {
                "fold": k,
                "train": len(tr),
                "test": len(te),
                "gap_m": float(cKDTree(xy[tr]).query(xy[te])[0].min()) if xy is not None else None,
            }
        )

        def record(name, prob, amt, target=te):
            dest = estimates.setdefault(name, np.full((n, 2), np.nan))
            dest[target, 0] = prob
            dest[target, 1] = amt

        record("training_rate", y[tr].mean(), np.median(val[tr]))
        if xy is not None:
            near = cKDTree(xy[tr]).query(xy[te], k=5)[1]
            record("nearby_5", y[tr][near].mean(axis=1), np.median(val[tr][near], axis=1))
        for name, x in features.items():
            a, b = x[tr], x[te]
            record(name, estimate(a, b, y[tr]), np.expm1(estimate(a, b, np.log1p(val[tr]))))
    assert (fold >= 0).all()
    if rules:
        for name, p in rules.items():
            estimates[name] = np.c_[p, np.full(n, np.nan)]
    return estimates, fold, checks


def choose(p, g, tiebreak):
    mask = np.zeros(len(p), bool)
    for block in np.unique(g):
        j = np.flatnonzero(g == block)
        if len(j) < 4:
            continue
        k = (len(j) + 3) // 4
        mask[j[np.lexsort((tiebreak[j], -p[j]))[:k]]] = True
    return mask


def auc(y, p):
    n = y.sum()
    if n == 0 or n == len(y):
        return None
    return float((rankdata(p)[y == 1].sum() - n * (n + 1) / 2) / (n * (len(y) - n)))


def comparison(y, selection, reference, groups):
    """Paired area cluster bootstrap, conditional on fixed out-of-fold scores."""
    q = (
        pd.DataFrame(
            {
                "g": groups,
                "p": selection * y,
                "b": reference * y,
                "n": selection.astype(int),
                "m": reference.astype(int),
            }
        )
        .groupby("g")
        .sum()
    )
    assert (q.n == q.m).all()
    q = q[q.n > 0]
    if not len(q):
        raise ValueError("No group has four candidates")
    n = q.n.to_numpy()
    diff = (q.p - q.b).to_numpy()
    rng = np.random.default_rng(SEED)
    idx = rng.integers(len(n), size=(10000, len(n)))
    ci = np.percentile(100 * diff[idx].sum(1) / n[idx].sum(1), [2.5, 97.5])
    loo = 100 * (diff.sum() - diff) / (n.sum() - n) if len(n) > 1 else None
    return {
        "selected": int(n.sum()),
        "wins": int(q.p.sum()),
        "reference_wins": int(q.b.sum()),
        "gain_per_100": float(100 * diff.sum() / n.sum()),
        "groups": len(n),
        "different_groups": int(np.sum(diff != 0)),
        "equal_group_gain": float(100 * np.mean(diff / n)),
        "interval": ci.tolist() if len(n) > 1 else None,
        "omit_one_range": [float(loo.min()), float(loo.max())] if loo is not None else None,
        "break_even_budget_ratio": float(q.p.sum() / q.b.sum()) if q.b.sum() else None,
    }


def bounds(y, selection, reference):
    """A shared unknown site has the same outcome for both methods."""
    assert selection.sum() == reference.sum() > 0
    delta = selection.astype(int) - reference.astype(int)
    observed = np.nansum(delta * y)
    missing = delta[np.isnan(y)]
    return [
        float(100 * (observed + v) / selection.sum())
        for v in [np.minimum(0, missing).sum(), np.maximum(0, missing).sum()]
    ]


def summary(y, amount, estimates, groups, fold, reference, score_only=(), codes=None):
    y, amount, groups = map(np.asarray, (y, amount, groups))
    assert len(y) == len(groups) == len(amount)
    tie = np.random.default_rng(SEED).random(len(y))
    enough = pd.Series(groups).map(pd.Series(groups).value_counts()).values >= 4
    k = np.isfinite(y) & enough
    k &= pd.Series(groups).map(pd.Series(groups[k]).value_counts()).fillna(0).values >= 4
    obs = y[k]
    assert set(np.unique(obs)).issubset({0, 1})
    n = int(k.sum())
    result = {
        "records": len(y),
        "observed": int(np.isfinite(y).sum()),
        "eligible": n,
        "eligible_successes": int(obs.sum()),
        "reference": reference,
        "methods": {},
    }
    raw = pd.DataFrame(
        {
            "id": codes if codes is not None else np.arange(len(y)),
            "area": pd.factorize(groups, sort=True)[0],
            "fold": fold,
            "outcome": y,
            "measurement": amount,
            "eligible": k,
        }
    )
    choices = {}
    all_choices = {}
    for name, (p, a) in ((name, mat.T) for name, mat in estimates.items()):
        if not np.isfinite(p).all():
            raise ValueError("Non-finite score " + name)
        choices[name] = choose(p[k], groups[k], tie[k])
        all_choices[name] = choose(p, groups, tie)
        raw[name + "_score"] = p
        raw[name + "_estimate"] = a
        raw[name + "_pick"] = False
        raw.loc[k, name + "_pick"] = choices[name]
    for name, (p, a) in ((name, mat.T) for name, mat in estimates.items()):
        sel = choices[name]
        row = comparison(obs, sel, choices[reference], groups[k])
        row.update(
            success_per_100=100 * row["wins"] / row["selected"],
            false_selections=row["selected"] - row["wins"],
            missed=int(obs.sum()) - row["wins"],
            auc=auc(obs, p[k]),
        )
        if name not in score_only:
            assert np.all((p >= 0) & (p <= 1))
            row.update(brier=float(np.mean((p[k] - obs) ** 2)), mean_forecast=float(p[k].mean()))
        if np.isfinite(a[k]).all():
            row.update(
                mae=float(np.mean(np.abs(a[k] - amount[k]))),
                median_ae=float(np.median(np.abs(a[k] - amount[k]))),
            )
        if not np.isfinite(y).all():
            row["unknown_bounds_per_100"] = bounds(y, all_choices[name], all_choices[reference])
            row["all_quota"] = int(all_choices[name].sum())
        result["methods"][name] = row
    return result, raw
