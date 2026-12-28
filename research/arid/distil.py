"""AI site scores: how well they rank wells, and a 'student' model that imitates them for every well.

The readers never saw a yield. The student is trained on their scores only, so its output is an input that
uses no outcome and can be built for sealed wells without touching their yields."""

import glob
import sys

import numpy as np
import pandas as pd

import features
import recipes
from bench import boosted, bootstrap, inside, overall, z
from common import CACHE

GROUPS = ["shape", "streams", "wide", "geo05", "geology", "geophysics", "climate"]


def scores():
    out = []
    for tag in ("s", "t"):
        key = pd.read_csv(CACHE / f"singles_key_{tag}.csv").set_index("card").well
        s = pd.concat([pd.read_csv(p, usecols=[0, 1], names=["card", "score"], header=0) for p in sorted(glob.glob(str(CACHE / f"pairs/{tag}_scores_*.csv")))])
        s["score"] = pd.to_numeric(s.score, errors="coerce")
        s = s.dropna().drop_duplicates("card").set_index("card")
        out.append(pd.Series(s.score.to_numpy(float), index=key.reindex(s.index).to_numpy()))
    s = pd.concat(out)
    return s[s.index.notna()].groupby(level=0).mean()


def student(save=True):
    s = scores()
    f = features.table(GROUPS)
    cols = [c for c in f.columns if f[c].dtype != object and not c.startswith(recipes.STRICT)]
    x = f[cols].to_numpy(np.float32)
    at = f.index.get_indexer(s.index)
    pos = pd.read_pickle(CACHE / "positions.pkl").loc[s.index]
    sq = pos.square.to_numpy()
    # honest check: predict each scored well from wells in other squares
    uniq = np.unique(sq)
    rng = np.random.default_rng(0)
    fold = dict(zip(uniq, rng.integers(0, 5, len(uniq))))
    fo = np.array([fold[q] for q in sq])
    held = np.zeros(len(s))
    for k in range(5):
        m = boosted(n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=10, colsample_bytree=0.3)
        held[fo == k] = m.fit(x[at[fo != k]], s.to_numpy()[fo != k]).predict(x[at[fo == k]])
    print("student vs reader on held-out squares: rank correlation", round(float(pd.Series(held).corr(s.reset_index(drop=True), method="spearman")), 3), "wells", len(s))
    m = boosted(n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=10, colsample_bytree=0.3)
    p = pd.Series(m.fit(x[at], s.to_numpy()).predict(x), index=f.index, name="ai_student")
    p.loc[s.index] = held  # scored wells keep their out-of-square value
    if save:
        p.to_frame().to_pickle(CACHE / "feat_student.pkl")
    return s, p


if __name__ == "__main__":
    from develop import data

    w, dev = data()
    y = pd.Series(np.log1p(dev.flow.to_numpy(float)), index=w.index)
    dry = recipes.drylands(w.index)
    s, p = student()
    s = s[s.index.isin(w.index[dry])]
    sq = w.square.loc[s.index].to_numpy()
    yy = y.loc[s.index].to_numpy()
    P = {n: pd.Series(np.load(CACHE / f"devpred_{n}.npy"), index=w.index) for n in sys.argv[1:]}
    rk = lambda v: z(pd.Series(np.asarray(v)).rank().to_numpy())
    cand = {"ai reader": s.to_numpy(), "ai student": p.loc[s.index].to_numpy()}
    for n, v in P.items():
        cand[n] = v.loc[s.index].to_numpy()
        cand[n + " + reader"] = rk(cand[n]) + 0.7 * rk(s.to_numpy())
    print("\non the", len(s), "wells the readers scored (squares with 5+):")
    t = {n: inside(yy, v, sq, least=5)[1] for n, v in cand.items()}
    b = bootstrap(t, 2000)
    for n in cand:
        print(f"  {n:26} inside {b[n].mean():.1f} ({np.percentile(b[n],2.5):.1f}-{np.percentile(b[n],97.5):.1f})  overall {overall(yy, cand[n]):.1f}")
    for n in P:
        d = b[n + " + reader"] - b[n]
        print(f"  gain from adding reader to {n}: {d.mean():+.2f} ({np.percentile(d,2.5):+.2f},{np.percentile(d,97.5):+.2f})")
    print("\nall development dryland wells, student blended in:")
    k = dry
    yk, sk = y.to_numpy()[k], w.square.to_numpy()[k]
    st = p.loc[w.index].to_numpy()[k]
    t = {"student": inside(yk, st, sk)[1]}
    for n, v in P.items():
        t[n] = inside(yk, v.to_numpy()[k], sk)[1]
        for wt in (0.3, 0.6):
            t[f"{n}+{wt}student"] = inside(yk, rk(v.to_numpy()[k]) + wt * rk(st), sk)[1]
    b = bootstrap(t, 2000)
    for n in t:
        print(f"  {n:26} inside {b[n].mean():.2f}")
    for n in P:
        d = b[f"{n}+0.6student"] - b[n]
        print(f"  gain {n}: {d.mean():+.2f} ({np.percentile(d,2.5):+.2f},{np.percentile(d,97.5):+.2f})")
