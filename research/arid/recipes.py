"""Every recipe tried in development. A recipe returns out-of-square predictions for the development wells."""

import numpy as np
import pandas as pd

import features
from bench import boosted, crossfit, gentle, study05, z
from common import CACHE

RECIPES = {}
ARIDITY = "cl_a_aridity"  # Australian station rainfall over CHELSA evaporation; chosen before any drylands score


def recipe(f):
    RECIPES[f.__name__] = f
    return f


def drylands(index):
    """Aridity index below 0.5. Until the climate layer exists every well counts (pipeline tests only)."""
    path = CACHE / "feat_climate.pkl"
    if not path.exists():
        print("WARNING: no climate layer yet, every well treated as dryland")
        return np.ones(len(index), bool)
    return (pd.read_pickle(path).loc[index, ARIDITY] < 0.5).to_numpy()


def matrix(index, groups, drop=()):
    """Numeric inputs for the wells. Text columns become a code ordered by how common the label is,
    worked out over every well with no outcome involved."""
    f = features.table(groups)
    out = {}
    for c in f:
        if any(c.startswith(d) for d in drop):
            continue
        if f[c].dtype == object or str(f[c].dtype).startswith(("str", "category")):
            order = f[c].fillna("").value_counts().index
            out[c + "__code"] = f[c].fillna("").map({k: i for i, k in enumerate(order)}).astype("float32")
        else:
            out[c] = f[c].astype("float32")
    return pd.DataFrame(out, index=f.index).loc[index]


def fast(a, y, b):
    """A lighter learner for development sweeps."""
    m = boosted(n_estimators=500, learning_rate=0.04, num_leaves=31, min_child_samples=60, colsample_bytree=0.3)
    return m.fit(a, y).predict(b)


def simple(groups, learner=fast, with_xy=True, drop=()):
    def run(w, dev, y, xy, fold):
        x = matrix(w.index, groups, drop).to_numpy()
        if with_xy:
            x = np.c_[xy, x]
        return crossfit(learner, x, y, xy, fold)

    return run


@recipe
def position(w, dev, y, xy, fold):
    return crossfit(gentle, xy, y, xy, fold)


RECIPES["shape_only05"] = simple(["shape"], study05, with_xy=False)
RECIPES["terrain05"] = simple(["shape", "streams"], study05)
RECIPES["f_position"] = lambda w, dev, y, xy, fold: crossfit(fast, xy, y, xy, fold)
RECIPES["f_terrain"] = simple(["shape", "streams"])
RECIPES["f_terrain_noxy"] = simple(["shape", "streams"], with_xy=False)
RECIPES["f_wide"] = simple(["shape", "streams", "wide"])
RECIPES["f_sat"] = simple(["sat"], with_xy=False)
RECIPES["f_terrain_sat"] = simple(["shape", "streams", "sat"])
RECIPES["f_world"] = simple(["world"], drop=("wd_x_", "wd_sa_"))
RECIPES["f_terrain_wide_world"] = simple(["shape", "streams", "wide", "world"], drop=("wd_x_", "wd_sa_"))
RECIPES["f_terrain_wide_world_sat"] = simple(["shape", "streams", "wide", "world", "sat"], drop=("wd_x_", "wd_sa_"))
RECIPES["f_terrain_wide_world_dtb"] = simple(["shape", "streams", "wide", "world"], drop=("wd_sa_",))


STRICT = ("wd_x_", "wd_sa_", "geo_palaeo", "geo_sfault", "geo_pchan", "geo_karst", "cl_a_regolith", "cl_w_bedrock")  # kept out of every main recipe
RECIPES["study05"] = simple(["shape", "streams", "geo05"], study05)
RECIPES["earlier"] = lambda w, dev, y, xy, fold: crossfit(
    gentle, np.c_[xy, matrix(w.index, ["geo05"]).filter(like="surf_").to_numpy()], y, xy, fold)
RECIPES["f_study05"] = simple(["shape", "streams", "geo05"])
RECIPES["f_geo"] = simple(["shape", "streams", "geology"], drop=STRICT)
RECIPES["f_gp"] = simple(["shape", "streams", "geophysics"])
RECIPES["f_core"] = simple(["shape", "streams", "wide", "geo05", "geology", "geophysics", "world"], drop=STRICT)
RECIPES["f_core_sat"] = simple(["shape", "streams", "wide", "geo05", "geology", "geophysics", "world", "sat"], drop=STRICT)


def lagged(groups, learner=fast, drop=STRICT, unit="geo_unit"):
    """Adds what the nearest training wells in other squares gave, overall and on the same map unit."""
    from scipy.spatial import cKDTree

    from lag import lag

    def run(w, dev, y, xy, fold):
        x = np.c_[xy, matrix(w.index, groups, drop).to_numpy()]
        u = features.build("geology").loc[w.index, unit].to_numpy()
        sq = w.square.to_numpy()
        p = np.full(len(y), np.nan)
        for j in np.unique(fold):
            b, a = np.where(fold == j)[0], np.where(fold != j)[0]
            a = a[cKDTree(xy[b]).query(xy[a])[0] > 1250.0]
            la = lag(xy[a], y[a], sq[a], u[a], xy[a], sq[a], u[a])
            lb = lag(xy[a], y[a], sq[a], u[a], xy[b], sq[b], u[b])
            p[b] = learner(np.c_[x[a], la], y[a], np.c_[x[b], lb])
        return p

    return run


RECIPES["f_llm"] = simple(["shape", "streams", "llm"])
RECIPES["f_llm_only"] = simple(["llm"], with_xy=False)
RECIPES["f_study05_llm"] = simple(["shape", "streams", "geo05", "llm"])
RECIPES["f_core_llm"] = simple(["shape", "streams", "wide", "geo05", "geology", "geophysics", "world", "llm"], drop=STRICT)
RECIPES["f_core_llm_lag"] = lagged(["shape", "streams", "wide", "geo05", "geology", "geophysics", "world", "llm"])
def nuisance(groups, learner=fast, drop=STRICT):
    """Drilling year and stated purpose go in during training only, so the model can set aside what they explain.
    Every well is then predicted as if drilled in the same year for the same purpose."""

    def run(w, dev, y, xy, fold):
        x = np.c_[xy, matrix(w.index, groups, drop).to_numpy()]
        year = pd.to_datetime(dev.DRILL_DATE, errors="coerce").dt.year.to_numpy(float)
        purpose = dev.PURP_DESC.fillna("none")
        order = purpose.value_counts().index
        pc = purpose.map({k: i for i, k in enumerate(order)}).to_numpy(float)
        a = np.c_[x, year, pc]
        b = np.c_[x, np.full(len(x), 1990.0), np.zeros(len(x))]

        def fit(xa, ya, xb):
            return learner(xa, ya, xb)

        from scipy.spatial import cKDTree

        p = np.full(len(y), np.nan)
        for j in np.unique(fold):
            te, tr = np.where(fold == j)[0], np.where(fold != j)[0]
            tr = tr[cKDTree(xy[te]).query(xy[tr])[0] > 1250.0]
            p[te] = fit(a[tr], y[tr], b[te])
        return p

    return run


def tuned(**k):
    def fit(a, y, b):
        base = dict(n_estimators=500, learning_rate=0.04, num_leaves=31, min_child_samples=60, colsample_bytree=0.3)
        return boosted(**(base | k)).fit(a, y).predict(b)

    return fit


T5 = ["shape", "streams", "geo05"]
RECIPES["f_s05_nuis"] = nuisance(T5)
RECIPES["f_s05_reg"] = simple(T5, tuned(num_leaves=15, min_child_samples=200, n_estimators=800, learning_rate=0.03))
RECIPES["f_s05_big"] = simple(T5, tuned(num_leaves=63, min_child_samples=30, n_estimators=800, learning_rate=0.03))
RECIPES["f_s05_huber"] = simple(T5, tuned(objective="huber"))
RECIPES["f_s05_col1"] = simple(T5, tuned(colsample_bytree=0.1, n_estimators=800))
def gauss(learner):
    """Fit on the rank of the outcome mapped to a bell curve, so extreme yields cannot dominate."""
    from scipy.stats import norm, rankdata

    def fit(a, y, b):
        return learner(a, norm.ppf(rankdata(y) / (len(y) + 1)), b)

    return fit


RECIPES["f_s05_l1"] = simple(T5, tuned(objective="l1"))
RECIPES["f_s05_gauss"] = simple(T5, gauss(fast))
RECIPES["f_s05_gauss_huber"] = simple(T5, gauss(tuned(objective="huber")))
RECIPES["f_s05_huber_col6"] = simple(T5, tuned(objective="huber", colsample_bytree=0.6))
RECIPES["f_s05_huber_1000"] = simple(T5, tuned(objective="huber", n_estimators=1000, learning_rate=0.02))
RECIPES["f_s05_huber_a03"] = simple(T5, tuned(objective="huber", alpha=0.3))
RECIPES["f_s05_fair"] = simple(T5, tuned(objective="fair"))
H = tuned(objective="huber", alpha=0.3)
ALL = ["shape", "streams", "wide", "geo05", "geology", "geophysics", "world", "climate", "llm"]
RECIPES["h_s05"] = simple(T5, H)
RECIPES["h_s05_llm"] = simple(T5 + ["llm"], H)
RECIPES["h_core"] = simple(["shape", "streams", "wide", "geo05", "geology", "geophysics", "world"], H, drop=STRICT)
RECIPES["h_core_llm"] = simple(["shape", "streams", "wide", "geo05", "geology", "geophysics", "world", "llm"], H, drop=STRICT)
RECIPES["h_all"] = simple(ALL, H, drop=STRICT)
RECIPES["h_all_nollm"] = simple([g for g in ALL if g != "llm"], H, drop=STRICT)
RECIPES["h_all_sat"] = simple(ALL + ["sat"], H, drop=STRICT)
RECIPES["h_s05_clim"] = simple(T5 + ["climate"], H, drop=STRICT)
def centred(groups, learner=H, drop=STRICT, scale=False):
    """Train on each well's yield relative to its own square, so the model spends itself on local contrasts."""
    from scipy.spatial import cKDTree

    def run(w, dev, y, xy, fold):
        x = np.c_[xy, matrix(w.index, groups, drop).to_numpy()]
        sq = pd.Series(w.square.to_numpy())
        p = np.full(len(y), np.nan)
        for j in np.unique(fold):
            b, a = np.where(fold == j)[0], np.where(fold != j)[0]
            a = a[cKDTree(xy[b]).query(xy[a])[0] > 1250.0]
            ya = pd.Series(y[a])
            g = ya.groupby(sq[a].to_numpy())
            t = ya - g.transform("mean")
            if scale:
                t = t / (g.transform("std").fillna(1) + 0.3)
            p[b] = learner(x[a], t.to_numpy(), x[b])
        return p

    return run


def ranker(groups, drop=STRICT, bins=8):
    """Boosted trees trained to order wells inside each square (lambdarank)."""
    from lightgbm import LGBMRanker
    from scipy.spatial import cKDTree

    def run(w, dev, y, xy, fold):
        x = np.c_[xy, matrix(w.index, groups, drop).to_numpy()]
        sq = w.square.to_numpy()
        p = np.full(len(y), np.nan)
        for j in np.unique(fold):
            b, a = np.where(fold == j)[0], np.where(fold != j)[0]
            a = a[cKDTree(xy[b]).query(xy[a])[0] > 1250.0]
            a = a[np.argsort(sq[a], kind="stable")]
            ya = pd.Series(y[a])
            lab = ya.groupby(sq[a]).transform(lambda v: np.floor(v.rank(pct=True) * bins * 0.999)).astype(int)
            sizes = pd.Series(sq[a]).groupby(sq[a], sort=False).size().to_numpy()
            m = LGBMRanker(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=60,
                           colsample_bytree=0.3, subsample=0.7, subsample_freq=1, reg_lambda=5, verbose=-1,
                           random_state=0, lambdarank_truncation_level=200, label_gain=list(range(bins)))
            m.fit(x[a], lab.to_numpy(), group=sizes)
            p[b] = m.predict(x[b])
        return p

    return run


def weighted(groups, learner_kw, drop=STRICT, old=0.4):
    """Older and undated records count less in training: their yields were measured more roughly."""
    from scipy.spatial import cKDTree

    def run(w, dev, y, xy, fold):
        x = np.c_[xy, matrix(w.index, groups, drop).to_numpy()]
        year = pd.to_datetime(dev.DRILL_DATE, errors="coerce").dt.year.to_numpy(float)
        wt = np.where(year >= 1970, 1.0, old)
        p = np.full(len(y), np.nan)
        for j in np.unique(fold):
            b, a = np.where(fold == j)[0], np.where(fold != j)[0]
            a = a[cKDTree(xy[b]).query(xy[a])[0] > 1250.0]
            base = dict(n_estimators=500, learning_rate=0.04, num_leaves=31, min_child_samples=60, colsample_bytree=0.3)
            p[b] = boosted(**(base | learner_kw)).fit(x[a], y[a], sample_weight=wt[a]).predict(x[b])
        return p

    return run


RECIPES["h_s05_centred"] = centred(T5)
RECIPES["h_s05_centred_scaled"] = centred(T5, scale=True)
RECIPES["r_s05"] = ranker(T5)
RECIPES["h_s05_weighted"] = weighted(T5, dict(objective="huber", alpha=0.3))
def robust05(a, y, b):
    """The Study 05 learner with two changes: a robust loss for the boosted trees, and extra trees fitted on
    the rank of the outcome mapped to a bell curve."""
    from scipy.stats import norm, rankdata
    from sklearn.ensemble import ExtraTreesRegressor

    m = boosted(n_estimators=1200, learning_rate=0.025, num_leaves=63, min_child_samples=60, colsample_bytree=0.2,
                objective="huber", alpha=0.3)
    e = ExtraTreesRegressor(300, min_samples_leaf=5, max_features=0.2, n_jobs=-1, random_state=0)
    a0, b0 = np.nan_to_num(a), np.nan_to_num(b)
    g = norm.ppf(rankdata(y) / (len(y) + 1))
    return z(m.fit(a, y).predict(b)) + z(e.fit(a0, g).predict(b0))


CORE7 = ["shape", "streams", "wide", "geo05", "geology", "geophysics", "world"]
RECIPES["e_s05"] = simple(T5, robust05)
RECIPES["e_core"] = simple(CORE7, robust05, drop=STRICT)
RECIPES["e_core_llm"] = simple(CORE7 + ["llm"], robust05, drop=STRICT)
RECIPES["s05_core_llm"] = simple(CORE7 + ["llm"], study05, drop=STRICT)
CORE = ["shape", "streams", "wide", "geo05", "geology", "geophysics", "world"]
RECIPES["f_core_lag"] = lagged(CORE)
RECIPES["f_terrain_lag"] = lagged(["shape", "streams"])


@recipe
def ny_transfer(w, dev, y, xy, fold):
    """The New York worldwide model, no retraining."""
    return pd.read_pickle(CACHE / "ny_transfer.pkl").loc[w.index].to_numpy()


def only(groups, keep, learner=H, drop=STRICT, base=None):
    """Like simple, but from the listed groups only the columns whose name contains one of `keep` are used."""

    def run(w, dev, y, xy, fold):
        b = matrix(w.index, base or [], drop) if base else None
        f = matrix(w.index, groups, drop)
        f = f[[c for c in f if any(k in c for k in keep)]]
        x = np.c_[xy, f.to_numpy()] if b is None else np.c_[xy, b.to_numpy(), f.to_numpy()]
        return crossfit(learner, x, y, xy, fold)

    return run


RECIPES["h_core_llm_veg"] = simple(CORE7 + ["llm", "veg"], H, drop=STRICT)
RECIPES["h_core_llm_veg1990"] = only(["veg"], ["_1990"], base=CORE7 + ["llm"])
RECIPES["h_veg_only"] = simple(["veg"], H, with_xy=False)
RECIPES["h_veg1990_only"] = only(["veg"], ["_1990"])
RECIPES["e_core_llm_veg1990"] = only(["veg"], ["_1990"], learner=robust05, base=CORE7 + ["llm"])
