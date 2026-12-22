"""Compare how far a leak, a demand change and a layout change move the lab spectra. Standard library only."""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path
import sys
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark as b

OUTPUT = b.RESULTS / 'shift.json'


def distance(data, x, y, model='nearest'):
    """Root mean square difference in dB per feature, so sensor groups of different size compare."""
    p, q = (b.features(data[k], model) for k in (x, y))
    return math.dist(p, q) / math.sqrt(len(p))


def summary(values):
    return dict(median=round(median(values), 4), low=round(min(values), 4),
                high=round(max(values), 4), pairs=len(values))


def shift(data, model='nearest'):
    leaks = [s for s in b.STATES if s != 'NL']
    # The same state on the other layout. Only NL pairs enter the headline comparison.
    across = {(f, s): distance(data, ('BR', f, s), ('LO', f, s), model) for f in b.FLOWS for s in b.STATES}
    layout = {f: across[f, 'NL'] for f in b.FLOWS}
    leak = {(l, f, s): distance(data, (l, f, s), (l, f, 'NL'), model)
            for l in b.LAYOUTS for f in b.FLOWS for s in leaks}
    demand = [distance(data, (l, f, 'NL'), (l, g, 'NL'), model)
              for l in b.LAYOUTS for f, g in combinations(b.FLOWS, 2)]
    # Two different leaks, same layout and demand. No condition was recorded twice, so this is the nearest thing to a floor.
    between = [distance(data, (l, f, s), (l, f, t), model)
               for l in b.LAYOUTS for f in b.FLOWS for s, t in combinations(leaks, 2)]
    return dict(leak=summary(leak.values()), demand=summary(demand), layout=summary(layout.values()),
                layout_exceeds_leak=sum(layout[k[1]] > v for k, v in leak.items()), comparisons=len(leak),
                check=dict(layout_every_state=summary(across.values()), between_leaks=summary(between),
                           same_leak_layout_exceeds=sum(across[k[1:]] > v for k, v in leak.items())),
                values=dict(leak=[round(v, 1) for v in leak.values()], demand=[round(v, 1) for v in demand],
                            layout=[round(v, 1) for v in layout.values()]))


def report():
    data = b.load()
    return {name: shift(data, model) for name, model in
            [('all', 'nearest'), ('shape', 'nearest_shape'), ('hydrophone', 'H'), ('accelerometer', 'A'), ('pressure', 'P')]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = report()
    for name, r in result.items():
        print(f"{name:14} leak {r['leak']['median']:5.1f} dB   demand {r['demand']['median']:5.1f} dB   "
              f"layout {r['layout']['median']:5.1f} dB   layout > leak in {r['layout_exceeds_leak']}/{r['comparisons']}, "
              f"{r['check']['same_leak_layout_exceeds']}/{r['comparisons']} on the same leak   "
              f"two leaks {r['check']['between_leaks']['median']:5.1f} dB")
    if args.write:
        OUTPUT.write_text(json.dumps(result, indent=2) + '\n')
    elif result != json.loads(OUTPUT.read_text()):
        raise ValueError('Stored shift analysis differs')
