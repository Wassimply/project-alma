"""How well can well positions alone predict yield? Planning checks before experiment A.

Uses open records from arid South Australia (WaterConnect, CC BY). It looks only at where wells
are, when they were drilled, how deep they are and what they gave. It never uses satellite, geology or geophysics.

    python3 research/position_only.py wells.json            needs numpy, scipy and curl
    python3 research/position_only.py wells.json --save     also writes results/groundwater/position.json

The first run downloads the wells to that file, in about twenty requests. Later runs reuse it.
The saved results hold scores and counts only. They never hold a well's position.
"""
import json, os, subprocess, sys, time
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import rankdata

SOURCE = "https://www.waterconnect.sa.gov.au/_layouts/15/DFW.SharePoint.WDD/WDDDMS.ashx/GetGridData?Box="
KEEP = "LAT LON YIELD STAT_DESC DRILL_DATE MAX_DEPTH".split()


def fetch(south, west, north, east):
    """All drillholes in a box. The service silently stops at 10,000 rows, so full boxes are split."""
    raw = subprocess.run(["curl", "-sSL", "-m", "110", "-A", "research-client", f"{SOURCE}{south},{west},{north},{east}"],
                         capture_output=True, check=True).stdout
    rows = json.loads(raw)
    time.sleep(1)
    if len(rows) < 10000:
        return rows
    y, x = (south + north) / 2, (west + east) / 2
    return fetch(south, west, y, x) + fetch(south, x, y, east) + fetch(y, west, north, x) + fetch(y, x, north, east)


def download(path):
    rows = [r for south in (-29, -32) for west in (129, 132, 135, 138) for r in fetch(south, west, south + 3, west + 3)]
    wells = {r["DHNO"]: [r.get(k) for k in KEEP] for r in rows if r.get("CLASS") == "WW"}
    with open(path, "w") as f:
        json.dump(wells, f)


def in_mine(lat, lon):  # two uranium mines with hundreds of near-identical wells
    return (-30.35 <= lat <= -29.95 and 139.3 <= lon <= 139.8) or (-31.85 <= lat <= -31.65 and 140.5 <= lon <= 140.8)


def auc(good, score):
    r, n = rankdata(score), good.sum()
    return (r[good].sum() - n * (n + 1) / 2) / (n * (len(good) - n))


def from_neighbours(train_xy, train_good, test_xy, k=10):
    """Share of good wells among the 10 nearest training wells, nearer ones counting more."""
    d, i = cKDTree(train_xy).query(test_xy, k)
    w = 1 / (d + 1)
    return (w * train_good[i]).sum(1) / w.sum(1), d[:, 0]


def score(xy, good, block_km, rng, folds=5):
    if block_km:
        cell = np.floor((xy + rng.random(2) * block_km) / block_km).astype(int)
        group = np.unique(cell, axis=0, return_inverse=True)[1].ravel()
    else:
        group = np.arange(len(xy))
    fold = rng.permutation(group.max() + 1)[group] % folds
    p, near = np.empty(len(xy)), np.empty(len(xy))
    for f in range(folds):
        test = fold == f
        p[test], near[test] = from_neighbours(xy[~test], good[~test], xy[test])
    return auc(good, p), np.median(near)


def likeness(xy, flow, km=50, smallest=5):
    """How alike the average yields of separate areas are, by distance. 1 is identical, 0 is unrelated."""
    cell, area = np.unique(np.floor(xy / km), axis=0, return_inverse=True)
    wells = np.bincount(area.ravel())
    mean = (np.bincount(area.ravel(), rankdata(flow)) / wells)[wells >= smallest]
    mean, centre = mean - mean.mean(), cell[wells >= smallest] * km
    a, b = np.triu_indices(len(mean), 1)
    apart = np.hypot(*(centre[a] - centre[b]).T)
    for low, high in (40, 90), (90, 180), (180, 300), (300, 400):
        near = (apart >= low) & (apart < high)
        yield low, high, (mean[a] * mean[b])[near].mean() / mean.var()


def report(every):
    """Every planning number, as plain data."""
    wells = [w for w in every if not in_mine(w[0], w[1]) and (w[2] is not None or w[3] == "DRY")]
    lat, lon = np.array([w[:2] for w in wells], float).T
    xy = np.column_stack([(lon - 135) * 111.32 * np.cos(np.radians(lat)), (lat + 29) * 110.9])
    flow = np.array([w[2] if w[2] is not None else 0 for w in wells], float)
    year = np.array([int(w[4][:4]) if w[4] else 0 for w in wells])
    good = flow > np.median(flow)
    rng = np.random.default_rng(0)
    splits = []
    for km in (0, 50, 100, 300):
        s = np.array([score(xy, good, km, rng) for _ in range(20)])
        splits.append({"block_km": km, "auc": round(s[:, 0].mean(), 4), "nearest_km": round(s[:, 1].mean(), 1)})
    old, new = (year > 0) & (year < 2000), year >= 2000
    later = lambda ok: round(auc(ok[new], from_neighbours(xy[old], ok[old], xy[new])[0]), 4)
    thresholds = []
    first = later(good)
    for least in (.2, .5, 1, 3):
        ok = flow >= least
        s = [round(np.mean([score(xy, ok, km, rng)[0] for _ in range(20)]), 4) for km in (0, 50, 100, 300)]
        thresholds.append({"at_least": least, "share": round(ok.mean(), 4), "auc": s, "later": later(ok)})
    depth = np.array([w[5] or np.nan for w in wells], float)
    known = ~np.isnan(depth)
    return {
        "source": "WaterConnect, Government of South Australia, CC BY. Arid zone, 26 to 32 S and 129 to 141 E.",
        "counted": "22 December 2026",
        "water_wells": len(every), "wells": len(wells), "dry": sum(w[3] == "DRY" for w in wells),
        "median_flow": round(float(np.median(flow)), 2), "splits": splits,
        "later": {"trained": int(old.sum()), "tested": int(new.sum()), "auc": first},
        "thresholds": thresholds,
        "depth_alone": {"wells": int(known.sum()), "auc": round(auc(good[known], depth[known]), 4)},
        "drilled_since": {str(y): round((year >= y).mean(), 4) for y in (1984, 2014, 2017)},
        "likeness": [{"from_km": a, "to_km": b, "value": round(v, 4)} for a, b, v in likeness(xy, flow)],
    }


def show(r):
    print(f"{r['water_wells']} water wells, {r['wells']} with a yield or marked DRY, {r['dry']} marked DRY, median {r['median_flow']:g} L/s")
    for s in r["splits"]:
        name = f"{s['block_km']} km blocks" if s["block_km"] else "random split"
        print(f"{name:14} AUC {s['auc']:.2f}   typical distance to the nearest training well {s['nearest_km']:.1f} km")
    print(f"trained before 2000, tested on {r['later']['tested']} later wells: AUC {r['later']['auc']:.2f}")
    print("other thresholds, AUC at random, 50, 100 and 300 km, then later wells:")
    for t in r["thresholds"]:
        print(f"  at least {t['at_least']:3} L/s, {t['share']:.0%} of wells:", " ".join(f"{v:.2f}" for v in t["auc"] + [t["later"]]))
    print(f"well depth alone, {r['depth_alone']['wells']} wells with a depth: AUC {r['depth_alone']['auc']:.2f}")
    print("drilled since", ", ".join(f"{y}: {v:.0%}" for y, v in r["drilled_since"].items()))
    print("likeness of average yield between 50 km areas:", ", ".join(f"{x['from_km']}-{x['to_km']} km {x['value']:.2f}" for x in r["likeness"]))


def load(path):
    if not os.path.exists(path):
        download(path)
    with open(path) as f:
        return list(json.load(f).values())


if __name__ == "__main__":
    save = "--save" in sys.argv
    paths = [a for a in sys.argv[1:] if a != "--save"]
    if len(paths) != 1:
        sys.exit(__doc__)
    found = report(load(paths[0]))
    show(found)
    if save:
        target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "groundwater")
        os.makedirs(target, exist_ok=True)
        with open(os.path.join(target, "position.json"), "w") as f:
            json.dump(found, f, indent=1)
            f.write("\n")
