"""Paired decisions with partial identification. A survey, not a hole, is a replicate."""

import math

import numpy as np
from scipy.stats import binom
from sklearn.metrics import average_precision_score, roc_auc_score

SEED = 92026


def shortlist(score, group, tie):
    score = np.asarray(score, float)
    group = np.asarray(group)
    tie = np.asarray(tie)
    if (
        not np.isfinite(score).all()
        or len(tie) != len(score)
        or len(group) != len(score)
    ):
        raise ValueError("Each candidate requires one score, group and tie priority")
    chosen = np.zeros(len(score), bool)
    for area in np.unique(group):
        ix = np.where(group == area)[0]
        if len(ix) >= 4:
            priority = np.lexsort((tie[ix], -score[ix]))
            chosen[ix[priority[: math.ceil(len(ix) / 4)]]] = True
    return chosen


def gain_bounds(y, chosen, ref):
    y = np.asarray(y, float)
    if chosen.sum() != ref.sum() or chosen.sum() == 0:
        raise ValueError("Quotas must be identical and nonempty")
    if not np.isin(y[np.isfinite(y)], [0, 1]).all():
        raise ValueError("Binary outcome required")
    delta = chosen.astype(int) - ref.astype(int)
    certain = np.nansum(delta * y)
    unknown = delta[~np.isfinite(y)]
    return [
        float(100 * (certain + fn(unknown, 0).sum()) / chosen.sum())
        for fn in (np.minimum, np.maximum)
    ]


def exact_area_test(lower, upper, claims=8):
    """Conservative one-sided test for strict wins. Median CI by order statistics."""
    a, b = np.asarray(lower, float), np.asarray(upper, float)
    if (
        not isinstance(claims, int)
        or claims < 1
        or a.ndim != 1
        or not len(a)
        or a.shape != b.shape
        or (a > b).any()
        or (a < -100).any()
        or (b > 100).any()
        or not np.isfinite(a + b).all()
    ):
        raise ValueError("Invalid independent survey bounds")
    n = len(a)
    wins = int(sum(a > 0))
    p = float(binom.sf(wins - 1, n, 0.5))
    ks = [k for k in range(1, n // 2 + 1) if binom.cdf(k - 1, n, 0.5) <= 0.025]
    # Largest order statistic giving one-sided familywise 95% coverage.
    simultaneous = [
        k for k in range(1, n // 2 + 1) if binom.cdf(k - 1, n, 0.5) <= 0.05 / claims
    ]
    ci = (
        [float(np.sort(a)[ks[-1] - 1]), float(np.sort(b)[-ks[-1]])]
        if ks
        else [-100, 100]
    )
    return dict(
        surveys=n,
        wins=wins,
        p=p,
        corrected_p=min(1.0, p * claims),
        reliable=p <= 0.05 / claims,
        simultaneous_lower_median=float(np.sort(a)[simultaneous[-1] - 1])
        if simultaneous
        else -100,
        median_interval_95=ci,
        median_bounds=[float(np.median(a)), float(np.median(b))],
        leave_one_out_lower_median=[float(np.median(np.delete(a, i))) for i in range(n)]
        if n > 1
        else [],
    )


def power_table(claims=8):
    n = np.arange(1, 2001)
    critical = binom.isf(0.05 / claims, n, 0.5).astype(int) + 1
    rates = {}
    for p in (0.6, 0.7, 0.8, 0.9):
        power = binom.sf(critical - 1, n, p)
        reached = np.flatnonzero(power >= 0.8)
        rates[str(p)] = dict(
            first_n_at_80pct=int(n[reached[0]]) if len(reached) else None,
            power={str(i): float(power[i - 1]) for i in (4, 8, 12, 20, 40, 80)},
        )
    return dict(
        claims=claims,
        rates=rates,
        first_possible=int(n[critical <= n][0]),
        assumptions="Independent surveys, strict wins, one-sided exact binomial with Bonferroni adjustment. Design scenarios only.",
    )


def budget_frontier(
    scores, reference, group, tie, y, screen_per_site, reference_screen=0
):
    """Common spend in units of a single follow-up. Price paid for ALL screened sites."""
    y = np.asarray(y, float)
    g = np.asarray(group)
    tie = np.asarray(tie)

    def rank(x, available):
        ix = np.flatnonzero(available)
        return ix[np.lexsort((tie[ix], -np.asarray(x)[ix]))]

    marks = [np.zeros(len(y), bool), np.zeros(len(y), bool)]
    cost = [0.0, 0.0]
    for a in np.unique(g):
        use = g == a
        n = use.sum()
        if n < 4:
            continue
        total = math.ceil(n / 4) + n * reference_screen
        for i, (s, rate) in enumerate(
            ((scores, screen_per_site), (reference, reference_screen))
        ):
            if rate < 0:
                raise ValueError("Negative price")
            if n * rate > total:
                return dict(feasible=False)
            selected = rank(s, use)[: int(np.floor(total - rate * n + 1e-9))]
            marks[i][selected] = True
            cost[i] += len(selected) + rate * n
    contrast = marks[0].astype(int) - marks[1].astype(int)
    miss = contrast[~np.isfinite(y)]
    base = np.nansum(y * contrast)
    hits = [int(np.nansum(y[q])) for q in marks]
    return dict(
        feasible=True,
        picks=[int(q.sum()) for q in marks],
        hits=hits,
        cost=cost,
        cost_per_confirmed=[float(s / h) if h else None for s, h in zip(cost, hits)],
        net_bounds=[float(base + f(miss, 0).sum()) for f in (np.minimum, np.maximum)],
    )


def score_all(d, y, group, reference, probabilities, tie=None):
    y = np.asarray(y, float)
    group = np.asarray(group)
    if tie is None:
        tie = np.random.default_rng(SEED).permutation(len(y))
    ok = np.isfinite(y)
    base = shortlist(d[reference], group, tie)
    nref = float(np.nansum(y[base]))
    results = {}
    for name, v in d.items():
        x = np.asarray(v, float)
        chosen = shortlist(x, group, tie)
        hits = int(np.nansum(y[chosen]))
        info = dict(
            picks=int(chosen.sum()),
            confirmed=hits,
            unresolved=int(sum(chosen & ~ok)),
            common=int(sum(chosen & base)),
            gain_bounds_per100=gain_bounds(y, chosen, base),
            tie_range=ties(x, group, y),
            confirmed_break_even_ratio=hits / nref if nref else None,
        )
        if len(set(y[ok])) == 2:
            info.update(
                auc=float(roc_auc_score(y[ok], x[ok])),
                ap=float(average_precision_score(y[ok], x[ok])),
            )
        if name in probabilities:
            assert np.all((x >= 0) & (x <= 1))
            info["brier"] = float(np.mean((x[ok] - y[ok]) ** 2))
            info["calibration"] = [
                dict(
                    bin=int(k),
                    n=int(q.sum()),
                    mean_p=float(x[q].mean()),
                    actual=float(y[q].mean()),
                )
                for k in range(5)
                if (q := (ok & (np.minimum(4, (x * 5).astype(int)) == k))).any()
            ]
        info["equal_budget"] = {
            str(p): budget_frontier(x, d[reference], group, tie, y, p)
            for p in (0.0, 0.01, 0.05, 0.1)
        }
        results[name] = info
    uniform = sum(
        math.ceil(len(a) / 4) * float(np.nansum(a)) / len(a)
        for g in np.unique(group)
        if len(a := y[group == g]) >= 4
    )
    return dict(
        n=len(y),
        confirmed=int(np.nansum(y)),
        missing=int(sum(~ok)),
        reference=reference,
        methods=results,
        uniform_expected_confirmed=uniform,
    )


def ties(x, groups, y):
    """Range of confirmed hits over every tie resolution, not a sampling interval."""
    low = high = 0
    for g in np.unique(groups):
        m = groups == g
        n = int(m.sum())
        if n < 4:
            continue
        k = math.ceil(n / 4)
        cut = np.sort(x[m])[-k]
        sure = m & (x > cut)
        eq = m & (x == cut)
        hits = int(np.nansum(y[sure]))
        good = int(np.nansum(y[eq]))
        left = k - int(sure.sum())
        low += hits + max(0, left - (int(eq.sum()) - good))
        high += hits + min(good, left)
    return [low, high]
