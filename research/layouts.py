"""The strength of each planned test in PROPOSAL.md, using how real wells are spread over areas.

A map test compares two maps scored on the same wells and counts areas, not wells, as the independent
evidence. Two things have to be guessed, so each test is run at a hopeful and a cautious setting:
the share of a map's error that wells in one area have in common, and how alike the two maps' errors are.

Areas are 50 km squares. Neighbouring squares are not fully separate, so real layouts are also run with
100 km squares, and with 300 km squares in South Australia, where the likeness has been measured.

    python3 research/layouts.py            needs numpy and scipy, under a minute
    python3 research/layouts.py --save     also writes results/groundwater/strength.json
"""
import json, os, sys
import numpy as np
from scipy.stats import binom, norm, rankdata, t

SAME_KIND = (.3, .7), (.1, .9)  # two versions of one map: cautious, hopeful
OTHER_KIND = (.3, .5), (.1, .7)  # two different kinds of map make less similar errors
NO_USE = .03  # a gain below this is called no useful gain


def pair(rng, size, alike):
    z = rng.standard_normal((size, 2))
    return np.column_stack([z[:, 0], alike * z[:, 0] + np.sqrt(1 - alike ** 2) * z[:, 1]])


def auc_and_pull(score, good):
    """AUC, and how much each well pulls it up or down."""
    g, p, r = good.sum(), (~good).sum(), rankdata(score)
    share = np.zeros(len(good))
    share[good] = (r[good] - rankdata(score[good])) / p
    share[~good] = 1 - (r[~good] - rankdata(score[~good])) / g
    return share[good].mean(), share


def map_test(sizes, before, gain, setting, share_good=.5, clump=.2, runs=400, seed=3):
    """Chance of showing a gain, of showing a useful one, and of ruling a useful one out.
    clump, how much good wells bunch together, is measured on real yields."""
    (shared, alike), rng = setting, np.random.default_rng(seed)
    areas, area = len(sizes), np.repeat(np.arange(len(sizes)), sizes)
    n, shift, found = len(area), np.sqrt(2) * norm.ppf([before, before + gain]), np.zeros(3)
    for _ in range(runs):
        quality = np.sqrt(clump) * rng.standard_normal(areas)[area] + np.sqrt(1 - clump) * rng.standard_normal(n)
        good = quality > np.quantile(quality, 1 - share_good)
        error = np.sqrt(shared) * pair(rng, areas, alike)[area] + np.sqrt(1 - shared) * pair(rng, n, alike)
        score = error + good[:, None] * shift
        (a, x), (b, y) = auc_and_pull(score[:, 0], good), auc_and_pull(score[:, 1], good)
        pull = (y - x - (b - a)) / np.where(good, good.sum(), (~good).sum())
        margin = t.ppf(.975, areas - 1) * np.sqrt(areas / (areas - 1) * (np.bincount(area, pull) ** 2).sum())
        found += b - a - margin > 0, b - a - margin > NO_USE, b - a + margin < NO_USE
    return found / runs


def row(name, sizes, before, gain, settings=SAME_KIND, share_good=.5):
    runs = 200 if sum(sizes) > 3000 else 500
    low, high = (map_test(sizes, before, gain, s, share_good, runs=runs) for s in settings)
    none = [map_test(sizes, before, 0, s, share_good, runs=runs)[2] for s in settings]
    print(f'{name:46} {sum(sizes):5} wells {len(sizes):4} areas  +{gain}: a gain shows {low[0]:4.0%} to {high[0]:4.0%},'
          f' a useful one {low[1]:3.0%} to {high[1]:3.0%}. None: said clearly {none[0]:4.0%} to {none[1]:4.0%}')
    return {'wells': int(sum(sizes)), 'areas': len(sizes), 'before': before, 'gain': gain, 'share_good': share_good,
            'shows': [round(float(low[0]), 4), round(float(high[0]), 4)], 'useful': [round(float(low[1]), 4), round(float(high[1]), 4)],
            'none_said': [round(float(v), 4) for v in none]}


if __name__ == '__main__':
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'area_sizes.json')) as f:
        real = json.load(f)
    maps, other, pairs, two_step, places_luck, rejected = [], [], [], [], [], {}
    for test, place, gain, kind in (('HA', 'South Australia', .05, OTHER_KIND), ('HB', 'South Australia', .03, SAME_KIND),
                                    ('HC', 'California', .03, SAME_KIND), ('HC', 'Frome, South Australia', .03, SAME_KIND)):
        for size in '', ', 100 km', ', 300 km':
            if place + size in real:
                maps.append({'test': test, 'place': place, 'area_km': int(size[2:-3] or 50) if size else 50,
                             **row(f'{test}  {place}{size}', real[place + size], .70, gain, kind)})

    def also(key, name, *args, **named):
        other.append({'key': key, **row(name, *args, **named)})
    also('HB larger gain', 'HB  if the true gain is larger, 100 km', real['South Australia, 100 km'], .70, .05)
    also('HB larger gain, 300 km', 'HB  if the true gain is larger, 300 km', real['South Australia, 300 km'], .70, .05)
    also('HB one good in five', 'HB  if one well in five is good, 100 km', real['South Australia, 100 km'], .70, .03, share_good=.2)
    for areas, each in (10, 20), (20, 25), (40, 12), (40, 25):
        also('even', 'For comparison: evenly spread wells', [each] * areas, .70, .05)
    also('HE exploratory', 'HE  AI against gradient boosting, exploratory', [15] * 40, .75, .05, OTHER_KIND)
    also('HE claim', 'HE  AI against gradient boosting, for a claim', [20] * 60, .75, .05, OTHER_KIND)
    also('HE larger areas', 'HE  the same wells in 25 larger areas', [48] * 25, .75, .05, OTHER_KIND)

    rng = np.random.default_rng(1)
    print('\nHidden pairs, one better and one worse well')
    tests = pairs
    for pairs in (20, 42, 76):
        need = int(binom.isf(.05, pairs, .5)) + 1
        print(f'{pairs:4} pairs: {need} right to pass. By luck {binom.sf(need - 1, pairs, .5):.0%}. If right 60%, 65%, 70%, 80% of the time:',
              *(f'{binom.sf(need - 1, pairs, p):.0%}' for p in (.60, .65, .70, .80)))
        tests.append({'pairs': pairs, 'to_pass': need, 'passes': {str(p): round(float(binom.sf(need - 1, pairs, p)), 4) for p in (.5, .6, .65, .7, .8)}})
    print('  42 pairs, 21 or fewer right, so rejected:', ', '.join(f'{binom.cdf(21, 42, p):.0%} if truly right {p:.0%}' for p in (.5, .6, .65, .7)))
    rejected = {str(p): round(float(binom.cdf(21, 42, p)), 4) for p in (.5, .6, .65, .7)}
    print('  Two steps. 15 of 20 passes, 10 or fewer fails, otherwise 22 more pairs and 27 of all 42:')
    for p in .5, .7, .8:
        first, both = rng.binomial(20, p, 200000), rng.binomial(22, p, 200000)
        passed = (first >= 15) | ((first > 10) & (first + both >= 27))
        print(f'    right {p:.0%} of the time: passes {passed.mean():.0%}, fails at once {(first <= 10).mean():.0%}')
        two_step.append({'right': p, 'passes': round(float(passed.mean()), 4), 'fails_at_once': round(float((first <= 10).mean()), 4)})
    for places in 42, 14, 7:
        luck = np.sqrt(.2) * rng.standard_normal((40000, places))[:, np.arange(42) % places] + np.sqrt(.8) * rng.standard_normal((40000, 42))
        print(f'  42 pairs from {places} places that share some luck: {((luck > 0).sum(1) >= 27).mean():.0%} pass by luck')
        places_luck.append({'places': places, 'passes': round(float(((luck > 0).sum(1) >= 27).mean()), 4)})
    shown = 0
    for _ in range(2000):
        ai, expert = rng.random(155) < .75, rng.random(155) < .60
        wins, losses = int((ai & ~expert).sum()), int((expert & ~ai).sum())
        shown += binom.sf(wins - 1, wins + losses, .5) < .025
    print(f' 155 pairs, AI right 75%, experts right 60%: a lead shows {shown / 2000:.0%} of the time')

    experts = {'pairs': 155, 'ai_right': .75, 'experts_right': .60, 'shows': round(shown / 2000, 4)}

    depth_test, sealed = [], []
    print('\nDepth test: chance of passing "median error at most 20%" if the true median error is 15%, 20%, 30%')
    for holes in (10, 20):
        depth_test.append({'boreholes': holes, 'passes': {str(m): round(float((np.median(np.abs(np.random.default_rng(int(1000 * m)).normal(0, m / norm.ppf(.75), (40000, holes))), 1) <= .2).mean()), 4)
                                                          for m in (.15, .20, .30)}})
        print(f'{holes:4} boreholes:', *(f'{(np.median(np.abs(rng.normal(0, m / norm.ppf(.75), (40000, holes))), 1) <= .2).mean():.0%}'
                                         for m in (.15, .20, .30)))

    print('  20 boreholes, 5 or fewer within 20%:', ', '.join(f'{binom.cdf(5, 20, 2 * norm.cdf(.2 * norm.ppf(.75) / m) - 1):.0%} if the true median error is {m:.0%}' for m in (.15, .20, .30, .40)))
    print('\nSealed predictions, 60 holes: chance that the 95% range of a map with AUC 0.70 stays above 0.5')
    for failing in (.5, .3, .2):
        good, shown = np.arange(60) >= 60 * failing, 0
        for _ in range(4000):
            value, share = auc_and_pull(rng.standard_normal(60) + good * np.sqrt(2) * norm.ppf(.7), good)
            shown += value - 1.96 * np.sqrt(sum(share[k].var(ddof=1) / k.sum() for k in (good, ~good))) > .5
        print(f'{failing:5.0%} of holes fail: {shown / 4000:.0%}')
        sealed.append({'failing': failing, 'shows': round(shown / 4000, 4)})

    if '--save' in sys.argv:
        target = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'groundwater')
        os.makedirs(target, exist_ok=True)
        with open(os.path.join(target, 'strength.json'), 'w') as f:
            json.dump({'note': 'Simulations made on 22 December 2026, before any experiment. Each pair of numbers runs from cautious to hopeful guesses.',
                       'no_use_below': NO_USE, 'maps': maps, 'other': other, 'pairs': tests, 'rejected_42': rejected, 'two_step': two_step,
                       'places': places_luck, 'experts': experts, 'depth': depth_test, 'sealed_60': sealed}, f, indent=1)
            f.write('\n')
