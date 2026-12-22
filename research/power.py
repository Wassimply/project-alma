"""How many test wells are needed to show that a sensor improves a groundwater map?

Simulates two maps scored on the same wells, then compares their AUCs with a paired
DeLong test at the 5% level. Half the wells are good and half poor. How closely the two
maps' scores agree (their correlation) is a guess and changes the answer a lot, so the
script prints three values.

Real wells cluster: wells in one area share geology and share the map's local errors. The last
table repeats the test with that sharing. It counts areas, not wells, as the independent evidence.
Run: python3 research/power.py (needs numpy and scipy, under a minute)
"""
import numpy as np
from scipy.stats import norm, t


def pair(rng, size, correlation):
    """Two columns of normal noise with the given correlation."""
    z = rng.standard_normal((size, 2))
    return np.column_stack([z[:, 0], correlation * z[:, 0] + np.sqrt(1 - correlation ** 2) * z[:, 1]])


def placements(good, poor):
    wins = (good[:, None] > poor[None, :]) + .5 * (good[:, None] == poor[None, :])
    return wins.mean(), wins.mean(1), wins.mean(0)


def power(wells, before, after, correlation=.7, runs=1000, seed=7):
    rng = np.random.default_rng(seed)
    good = poor = wells // 2
    shift = np.sqrt(2) * norm.ppf([before, after])
    found = 0
    for _ in range(runs):
        G = pair(rng, good, correlation) + shift
        P = pair(rng, poor, correlation)
        a, b = (placements(G[:, k], P[:, k]) for k in (0, 1))
        variance = np.var(b[1] - a[1], ddof=1) / good + np.var(b[2] - a[2], ddof=1) / poor
        found += (b[0] - a[0]) / np.sqrt(max(variance, 1e-12)) > 1.96
    return found / runs


def clustered(areas, per_area, before, after, shared, correlation=.7, runs=400, seed=1):
    """Chance that the test calls a difference, treating areas (first value) or wells as independent."""
    rng = np.random.default_rng(seed)
    n, area = areas * per_area, np.repeat(np.arange(areas), per_area)
    shift, hits = np.sqrt(2) * norm.ppf([before, after]), np.zeros(2)
    a, b = np.sqrt(shared), np.sqrt(1 - shared)
    for _ in range(runs):
        quality = a * rng.standard_normal(areas)[area] + b * rng.standard_normal(n)
        good = quality > np.median(quality)
        error = a * pair(rng, areas, correlation)[area] + b * pair(rng, n, correlation)
        score = error + good[:, None] * shift
        x, y = (placements(score[good, k], score[~good, k]) for k in (0, 1))
        gain, pull = y[0] - x[0], np.zeros(n)
        pull[good] = (y[1] - x[1] - gain) / good.sum()
        pull[~good] = (y[2] - x[2] - gain) / (~good).sum()
        by_area = np.sqrt(areas / (areas - 1) * (np.bincount(area, pull) ** 2).sum())
        hits += gain / by_area > t.ppf(.975, areas - 1), gain / np.sqrt((pull ** 2).sum()) > 1.96
    return hits / runs


if __name__ == '__main__':
    print('Chance of detecting a gain from AUC 0.75, scores correlated at 0.7')
    print('wells  +0.03  +0.05  +0.10')
    for wells in (59, 200, 500, 1400):
        print(f'{wells:5}', *(f'{power(wells, .75, .75 + gain):6.0%}' for gain in (.03, .05, .10)))
    print('\nChance of detecting +0.05 when the scores correlate at')
    print('wells    0.5    0.7    0.9')
    for wells in (18, 59, 200, 500):
        print(f'{wells:5}', *(f'{power(wells, .75, .80, correlation=c):6.0%}' for c in (.5, .7, .9)))
    print('\nClustered wells: chance of detecting +0.05, by share of luck wells in one area have in common')
    print('areas  wells each  total    0.1    0.3')
    for areas, per_area in ((10, 20), (20, 25), (40, 12), (40, 25), (100, 20)):
        print(f'{areas:5} {per_area:11} {areas * per_area:6}', *(f'{clustered(areas, per_area, .75, .80, s)[0]:6.0%}' for s in (.1, .3)))
    wrong = clustered(20, 25, .75, .75, .3, seed=5)
    print(f'\nNo real gain, 20 areas of 25 wells, 0.3 shared: called a gain {wrong[0]:.1%} of the time by area, {wrong[1]:.1%} if wells are wrongly treated as independent (should be 2.5%)')
