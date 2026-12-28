"""The one sealed test.

python final.py predict   train on development wells, predict sealed wells, write and hash the predictions.
                          Reads no sealed outcome.
python final.py score     read the sealed outcomes once and score the locked predictions.

Vault squares are never read for outcomes; their positions are used only to drop nearby training wells.
"""

import hashlib
import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import recipes
from bench import bootstrap, concordance, gentle, inside, overall, study05, z
from common import CACHE, OUT
from recipes import ALL, CORE7, STRICT, T5, H, matrix, robust05

LOCK = CACHE / "locked_predictions.pkl"
VEG = ["veg"] if (CACHE / "feat_veg.pkl").exists() else []


def rk(v):
    return z(pd.Series(np.asarray(v, float)).rank().to_numpy())


def predict():
    pos = pd.read_pickle(CACHE / "positions.pkl")
    dev = pd.read_pickle(CACHE / "dev.pkl")
    dev = dev[dev.flow.notna()]
    tr = pos.loc[dev.index]
    held = pos[pos.role.isin(["sealed", "vault"])]
    near = cKDTree(held[["x", "y"]].to_numpy()).query(tr[["x", "y"]].to_numpy())[0]
    keep = near > 1250.0
    tr, dev = tr[keep], dev[keep]
    te = pos[(pos.role == "sealed") & pos.scored]
    y = np.log1p(dev.flow.to_numpy(float))
    a_xy, b_xy = tr[["x", "y"]].to_numpy(), te[["x", "y"]].to_numpy()
    print(f"training wells {len(tr)} (dropped {int((~keep).sum())} within 1,250 m of held-out wells); sealed wells to predict {len(te)}", flush=True)

    def run(groups, learner, drop=(), only=None):
        a, b = matrix(tr.index, groups, drop), matrix(te.index, groups, drop)
        if only:
            a, b = a.filter(like=only), b.filter(like=only)
        return learner(np.c_[a_xy, a.to_numpy()], y, np.c_[b_xy, b.to_numpy()])

    p = pd.DataFrame(index=te.index)
    p["position"] = gentle(a_xy, y, b_xy)
    p["earlier"] = run(["geo05"], gentle, only="surf_")
    p["study05"] = run(T5, study05)
    p["ny_transfer"] = pd.read_pickle(CACHE / "ny_transfer.pkl").loc[te.index].to_numpy()
    print("baselines done", flush=True)
    p["trained_part"] = run(CORE7 + ["llm"], robust05, STRICT)
    p["ai_student"] = pd.read_pickle(CACHE / "feat_student.pkl").ai_student.loc[te.index].to_numpy()
    p["new"] = rk(p.trained_part) + 0.3 * rk(p.ai_student)
    print("new method done", flush=True)
    p["sat_model"] = run(ALL + ["sat"], H, STRICT)
    p["new_plus_satellite"] = rk(p.trained_part) + 0.3 * rk(p.ai_student) + rk(p.sat_model)
    if VEG:
        p["veg_model"] = run(CORE7 + ["llm"] + VEG, robust05, STRICT)
        p["new_plus_vegetation"] = rk(p.veg_model) + 0.3 * rk(p.ai_student)
    assert p.notna().all().all()
    p.to_pickle(LOCK)
    digest = hashlib.sha256(pd.util.hash_pandas_object(p, index=True).to_numpy().tobytes()).hexdigest()
    (OUT / "locked.json").write_text(json.dumps({"sha256": digest, "wells": len(p), "methods": list(p.columns), "training_wells": len(tr)}, indent=1) + "\n")
    print("locked", digest)


def top_tenth(y, p, square, least=20):
    """Of the wells ranked in the best tenth of their square, the share that are in the square's best fifth by yield."""
    hit = n = 0
    for s in pd.unique(square):
        i = np.where(square == s)[0]
        if len(i) < least:
            continue
        k = max(1, len(i) // 10)
        top = i[np.argsort(-p[i], kind="stable")[:k]]
        cut = np.quantile(y[i], 0.8)
        hit += (y[top] >= cut).sum() if cut > y[i].min() else 0
        n += k if cut > y[i].min() else 0
    return 100 * hit / max(n, 1), n


def score():
    p = pd.read_pickle(LOCK)
    lock = json.loads((OUT / "locked.json").read_text())
    digest = hashlib.sha256(pd.util.hash_pandas_object(p, index=True).to_numpy().tobytes()).hexdigest()
    assert digest == lock["sha256"], "predictions changed after locking"
    done = OUT / "sealed.json"
    assert not done.exists(), "the sealed wells were already scored"
    sealed = pd.read_pickle(CACHE / "sealed.pkl").loc[p.index]
    pos = pd.read_pickle(CACHE / "positions.pkl").loc[p.index]
    clim = pd.read_pickle(CACHE / "feat_climate.pkl").loc[p.index]
    y = np.log1p(sealed.flow.to_numpy(float))
    assert np.isfinite(y).all()
    sq = pos.square.to_numpy()
    ar = clim[recipes.ARIDITY].to_numpy()
    year = pd.to_datetime(sealed.DRILL_DATE, errors="coerce").dt.year.to_numpy(float)
    geo = pd.read_pickle(CACHE / "feat_geo05.pkl").loc[p.index]
    shares = geo[[c for c in geo if c.startswith("share_") and c.endswith("_1k")]]
    rock = shares.idxmax(axis=1).str.replace("share_", "").str.replace("_1k", "").to_numpy()
    sets = {
        "drylands": ar < 0.5,
        "arid (index under 0.2)": ar < 0.2,
        "semi-arid (0.2 to 0.5)": (ar >= 0.2) & (ar < 0.5),
        "latitude 26 to 32 S, drylands": (ar < 0.5) & (pos.lat.to_numpy() <= -26) & (pos.lat.to_numpy() >= -32),
        "all sealed wells": np.ones(len(p), bool),
        "drylands, drilled 2019 or later": (ar < 0.5) & (year >= 2019),
        "drylands, drilled 2010 or later": (ar < 0.5) & (year >= 2010),
    }
    for r in pd.unique(rock):
        sets[f"drylands, mostly {r}"] = (ar < 0.5) & (rock == r)
    out = {"locked_sha256": digest, "sets": {}}
    for label, k in sets.items():
        least = 10 if not label.startswith("drylands, drilled") else 8
        t = {m: inside(y[k], p[m].to_numpy()[k], sq[k], least)[1] for m in p.columns}
        if len(t["new"]) < 5:
            continue
        b = bootstrap(t, 4000)
        row = {"wells": int(k.sum()), "wells_in_scored_squares": int(t["new"].wells.sum()), "squares": len(t["new"]), "methods": {}, "new_minus": {}}
        for m in p.columns:
            row["methods"][m] = {
                "inside": round(float(100 * (t[m].wells * t[m].score).sum() / t[m].wells.sum()), 2),
                "low": round(float(np.percentile(b[m], 2.5)), 2),
                "high": round(float(np.percentile(b[m], 97.5)), 2),
                "region": round(float(overall(y[k], p[m].to_numpy()[k])), 2),
                "top_tenth_in_best_fifth": round(float(top_tenth(y[k], p[m].to_numpy()[k], sq[k])[0]), 1),
            }
        for new in [m for m in p.columns if m.startswith("new")]:
            for base in ("study05", "earlier", "position", "new"):
                if base == new:
                    continue
                d = b[new] - b[base]
                row["new_minus"][f"{new} - {base}"] = [round(float(d.mean()), 2), round(float(np.percentile(d, 2.5)), 2), round(float(np.percentile(d, 97.5)), 2), round(float((d <= 0).mean()), 4)]
        out["sets"][label] = row
        print(f"\n{label}: {row['wells']} wells, {row['squares']} squares")
        for m, v in row["methods"].items():
            print(f"  {m:20} inside {v['inside']:.2f} ({v['low']:.2f}-{v['high']:.2f})  region {v['region']:.2f}  top tenth {v['top_tenth_in_best_fifth']}")
        for n, v in row["new_minus"].items():
            print(f"  {n:34} {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f})")
    done.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    {"predict": predict, "score": score}[sys.argv[1]]()
