"""Depth to bedrock from a ground recording, read by AI and steadied by the landscape.

python depth.py prepare known|unused    landscape estimate, pictures and candidate peaks
node --env-file=../../.env read.mjs known|unused    GPT-6.3 Astra reads the pictures
                                        (Opus 5.6 readers save opus.json beside them)
python depth.py develop                 51 known boreholes and 322 expert peaks
python depth.py freeze                  lock the estimates for the unused stations
python depth.py score                   open the rock depths and score once
"""

import hashlib
import json
import sys

import matplotlib
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from scipy.spatial import cKDTree
from scipy.stats import norm
from sklearn.ensemble import RandomForestClassifier

from common import CACHE, OUT
from flow import features
from landscape import points
from recordings import LETTERS, SHAPE, F, curves, peaks, tallest
from stations import TO_UTM, fresh, well_name
from wells import query

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CITY = "nyc_longisland"  # different geology: scored on its own
REPEATS = ["FHVSR1", "FHVSR10"]  # same files as two development recordings, found after scoring


def usgs(lf):
    """Published USGS relation for New York valleys, as log(feet + 3)."""
    return np.log(366.85 * np.exp(lf) ** -1.038 + 3)


def landscape_estimate(s):
    """Log sediment thickness from terrain, maps and drainage, trained on wells over 5 km away."""
    t = pd.read_pickle(CACHE / "train.pkl")
    f = features()
    f = f[[c for c in f if not c.startswith("sat")]]
    rock = t.depth_to_bedrock_feet_bgs.to_numpy()
    drilled = t.well_depth_feet_bgs.to_numpy()
    seen = (rock >= 0) & (rock < 1500)
    never = (rock == -999) & (drilled > 5)  # finished in sediment: rock lies deeper
    far = cKDTree(s[["x", "y"]]).query(t[["x", "y"]])[0] > 5000
    k = (seen | never) & far
    y = np.log(np.where(never, np.maximum(drilled, 1), np.maximum(rock, 0)) + 3)[k]
    x, c, z = f.loc[t.dec_well_number].to_numpy()[k], never[k], y.copy()
    z[c] += 0.35

    def fit():
        return LGBMRegressor(
            n_estimators=400,
            learning_rate=0.04,
            num_leaves=40,
            min_child_samples=40,
            subsample=0.7,
            subsample_freq=1,
            colsample_bytree=0.5,
            reg_lambda=2,
            verbose=-1,
        ).fit(x, z)

    for _ in range(3):
        mean = fit().predict(x)
        sd = np.sqrt(np.mean((z - mean)[~c] ** 2))
        a = (y[c] - mean[c]) / sd
        z[c] = mean[c] + sd * np.exp(norm.logpdf(a) - norm.logsf(a))
    here = pd.concat([s[["x", "y"]].reset_index(drop=True), points(s.x, s.y)], axis=1)
    return fit().predict(here.to_numpy())


def picker(x, y):
    return [
        RandomForestClassifier(
            400, min_samples_leaf=4, max_features=0.35, n_jobs=-1, random_state=i
        ).fit(x, y)
        for i in range(3)
    ]


def chance(models, x):
    return np.mean([m.predict_proba(x)[:, 1] for m in models], 0)


def known_peaks():
    c = curves("known")
    t = peaks(c)
    lf, firm = np.log(c.f.to_numpy()), (c.f.notna() & c.firm).to_numpy()
    t["y"] = (abs(t.lf - lf[t.s]) < np.log(1.15)).astype(int)
    return c, t, firm


def picture(c, t, path):
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 6.2), sharex=True, height_ratios=[1.7, 1])
    m, sd = np.array(c.m), np.array(c.sd)
    a.fill_between(F, np.exp(m - sd), np.exp(m + sd), color="#cfd8ea")
    a.plot(F, np.exp(c.a), color="#888", lw=0.8, ls="--", label="first half")
    a.plot(F, np.exp(c.b), color="#888", lw=0.8, ls=":", label="second half")
    a.plot(F, np.exp(m), color="#1a2fd0", lw=2, label="median H/V")
    a.axhline(2, color="#b33", lw=0.8)
    a.set_ylim(0, max(np.exp(m[4:155]).max() * 1.28, 3))
    a.set_ylabel("H/V ratio")
    a.legend(fontsize=8, loc="lower left", ncol=3)
    for letter, p in zip(LETTERS, t.itertuples()):
        at = np.exp(p.lf), np.exp(p.amp)
        a.plot(*at, "o", ms=4, color="#c0261c")
        style = dict(ha="center", fontsize=13, weight="bold", color="#c0261c")
        a.annotate(letter, at, xytext=(0, 9), textcoords="offset points", **style)
    db = 20 / np.log(10)
    base = np.median(np.array(c.v) * db)
    b.plot(F, np.array(c.h) * db - base, color="#1a2fd0", lw=1.6, label="horizontal")
    b.plot(F, np.array(c.v) * db - base, color="#111", lw=1.6, label="vertical")
    b.set_ylabel("level, dB")
    b.set_xlabel("frequency, Hz")
    b.legend(fontsize=8)
    ticks = [0.3, 0.5, 1, 2, 3, 5, 10, 20, 40, 60]
    for x in (a, b):
        x.set_xscale("log")
        x.set_xlim(0.3, 60)
        x.grid(alpha=0.3, which="both")
        x.set_xticks(ticks, [str(v) for v in ticks])
    fig.tight_layout()
    fig.savefig(path, dpi=85)
    plt.close(fig)


def prepare(kind):
    """Anonymous pictures in random order. The key holds candidates and the landscape hint, never answers."""
    known_c, known_t, firm = known_peaks()
    c, t = (known_c, known_t) if kind == "known" else (curves(kind), None)
    t = peaks(c) if t is None else t
    if kind == "known":  # one survey left out at a time
        survey, t["p"] = c.survey.to_numpy()[t.s], 0.0
        for s in c.survey.unique():
            k = (survey != s) & firm[t.s]
            t.loc[survey == s, "p"] = chance(
                picker(t.loc[k, SHAPE], t.y[k]), t.loc[survey == s, SHAPE]
            )
        use = np.where(firm | c.rock.notna())[0]
    else:
        k = firm[known_t.s]
        t["p"] = chance(picker(known_t.loc[k, SHAPE], known_t.y[k]), t[SHAPE])
        use = np.arange(len(c))
    c["landscape"] = landscape_estimate(c)
    c.to_pickle(CACHE / f"stations_{kind}.pkl")
    t.to_pickle(CACHE / f"peaks_{kind}.pkl")
    folder, rows = CACHE / f"pictures_{kind}", []
    folder.mkdir(exist_ok=True)
    for j, q in enumerate(np.random.default_rng(11).permutation(use)):
        best = t[t.s == q].sort_values("p", ascending=False).head(7).sort_values("lf")
        picture(c.iloc[q], best, folder / f"R{j:03d}.png")
        feet = float(np.exp(c.landscape[q]) - 3)
        rows.append(
            dict(
                id=f"R{j:03d}",
                station=int(q),
                freq=[round(float(np.exp(v)), 2) for v in best.lf],
                height=[round(float(np.exp(v)), 1) for v in best.amp],
                thick=[round(max(feet / 1.9, 3)), round(max(feet, 4)), round(max(feet, 4) * 1.9)],
            )
        )
    (folder / "key.json").write_text(json.dumps(rows))
    print(len(rows), "pictures")


def estimates(kind):
    """Both readers' chances averaged; the depth leans on the landscape as far as they are unsure."""
    c = pd.read_pickle(CACHE / f"stations_{kind}.pkl")
    t = pd.read_pickle(CACHE / f"peaks_{kind}.pkl")
    folder = CACHE / f"pictures_{kind}"
    opus = {p["id"]: p for p in json.loads((folder / "opus.json").read_text())}
    top, learned = tallest(t), t.loc[t.groupby("s").p.idxmax()].set_index("s").lf
    rows = []
    for k in json.loads((folder / "key.json").read_text()):
        q, o = k["station"], opus[k["id"]]
        lf = np.log(k["freq"])
        astra = json.loads((folder / "astra" / f"{k['id']}.json").read_text())["probability"]
        a = np.array([astra[v] for v in LETTERS[: len(lf)]])
        b = np.full(len(lf), 0.01)
        for name in ("second", "best"):
            if o[name] in LETTERS[: len(lf)]:
                b[LETTERS.index(o[name])] = o["p_" + name]
        both = (a + b) / 2
        j, land = int(both.argmax()), c.landscape[q]
        p = float(np.clip(both[j], 0, 1))
        rows.append(
            dict(
                site=c.site[q],
                survey=c.survey[q],
                x=c.x[q],
                y=c.y[q],
                tallest_hz=np.exp(top[q]),
                learned_hz=np.exp(learned[q]),
                astra_hz=np.exp(lf[a.argmax()]),
                opus_hz=np.exp(lf[b.argmax()]),
                ai_hz=np.exp(lf[j]),
                p=p,
                earlier=usgs(top[q]),
                landscape=land,
                reading=usgs(lf[j]),
                new=p * usgs(lf[j]) + (1 - p) * land,
            )
        )
    return pd.DataFrame(rows)


def ordered(p, z, survey, w=None):
    good = every = 0.0
    for s in np.unique(survey):
        j = np.where(survey == s)[0]
        a = z[j][:, None] - z[j][None]
        v = (a != 0).astype(float)
        b = np.sign(np.round(p[j][:, None] - p[j][None], 9))
        k = np.ones(len(j)) if w is None else w[j]
        good += k @ (v * (1 + np.sign(a) * b) / 2) @ k
        every += k @ v @ k
    return 100 * good / every if every else np.nan


def weights(survey, draws, seed):
    """Resample stations inside each survey."""
    rng, out = np.random.default_rng(seed), np.zeros((draws, len(survey)))
    for s in np.unique(survey):
        j = np.where(survey == s)[0]
        for d in range(draws):
            out[d, j] = np.bincount(rng.integers(0, len(j), len(j)), minlength=len(j))
    return out


def span(v, digits=2):
    return [round(float(a), digits) for a in np.nanpercentile(v, [2.5, 97.5])]


def depth_scores(o, names, draws=20000):
    z, survey = np.log(o.rock.to_numpy() + 3), o.survey.to_numpy()
    w, out, rms, order = weights(survey, draws, 3), {}, {}, {}
    for n in names:
        p = o[n].to_numpy()
        e = p - z
        rms[n] = np.sqrt(w @ e**2 / w.sum(1))
        order[n] = np.array([ordered(p, z, survey, k) for k in w])
        out[n] = {
            "typical_error_factor": round(float(np.exp(np.sqrt(np.mean(e**2)))), 2),
            "range": span(np.exp(rms[n])),
            "median_error_factor": round(float(np.exp(np.median(abs(e)))), 2),
            "within_factor_1.5": round(float((abs(e) < np.log(1.5)).mean()), 3),
            "ranked_correctly": round(ordered(p, z, survey), 1),
            "ranked_range": span(order[n], 1),
            "log_error_minus_earlier": span(rms[n] - rms["earlier"], 3),
            "ranking_minus_earlier": span(order[n] - order["earlier"], 1),
        }
    return {"stations": len(o), "by_survey": o.survey.value_counts().to_dict(), "methods": out}


def peak_scores(o, draws=4000):
    o = o[o.f_usgs > 0]
    w = weights(o.survey.to_numpy(), draws, 4)
    w, out, base = w / w.sum(1, keepdims=True), {}, None
    for n in ("tallest", "learned", "astra", "opus", "ai"):
        e = abs(np.log(o[n + "_hz"].to_numpy() / o.f_usgs.to_numpy()))
        hit = (e < np.log(1.2)).astype(float)
        base = hit if base is None else base
        out[n] = {
            "agrees_with_expert": round(100 * float(hit.mean()), 1),
            "range": span(100 * (w @ hit), 1),
            "off_by_over_1.5x": round(100 * float((e > np.log(1.5)).mean()), 1),
            "minus_tallest": span(100 * (w @ (hit - base)), 1),
        }
    return {"stations": len(o), "readers": out}


def any_station(o, names, draws=2000):
    """Several stations can share one well. How much does the choice of station matter?"""
    rng, rows = np.random.default_rng(0), []
    for _ in range(draws):
        t = o.iloc[rng.permutation(len(o))].drop_duplicates("well")
        z = np.log(t.rock + 3)
        rows.append([np.exp(np.sqrt(np.mean((t[n] - z) ** 2))) for n in names])
    middle, low, high = np.percentile(rows, [50, 2.5, 97.5], axis=0).round(2)
    return {
        n: {"typical_error_factor": float(m), "range": [float(a), float(b)]}
        for n, m, a, b in zip(names, middle, low, high)
    }


def develop():
    o = estimates("known")
    c = pd.read_pickle(CACHE / "stations_known.pkl").set_index(["survey", "site"])
    at = c.loc[pd.MultiIndex.from_frame(o[["survey", "site"]])]
    o["rock"], o["f_usgs"] = at.rock.to_numpy(), at.f.where(at.firm).to_numpy()
    names = ["earlier", "landscape", "reading", "new"]
    holes = o[o.rock.notna()].reset_index(drop=True)
    out = {"peaks": peak_scores(o), "depth": depth_scores(holes, names)}
    (OUT / "development_depth.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


def freeze():
    path = CACHE / "frozen_depth.csv"
    assert not path.exists(), "already frozen"
    estimates("unused").to_csv(path, index=False)
    print(hashlib.sha256(path.read_bytes()).hexdigest())


def score():
    """Truth: the rock depth in the USGS list, else the nearest state well within 250 m that reached rock."""
    o = pd.read_csv(CACHE / "frozen_depth.csv")
    s = fresh().set_index("site").loc[o.site]
    o["f_usgs"], o["rock"], o["away"] = s.f_usgs.to_numpy(), s.rock.to_numpy(), 0.0
    path = CACHE / "rock_wells.csv"
    if not path.exists():
        query(
            select="dec_well_number,latitude,longitude,depth_to_bedrock_feet_bgs",
            where="latitude is not null and depth_to_bedrock_feet_bgs > 0",
            limit=200000,
            order="dec_well_number",
        ).to_csv(path, index=False)
    w = pd.read_csv(path)
    w = w[w.latitude.between(40.4, 45.1) & w.longitude.between(-79.9, -71.8)]
    xy = np.array(TO_UTM.transform(w.longitude, w.latitude)).T
    d, i = cKDTree(xy).query(o[["x", "y"]])
    near = o.rock.isna().to_numpy() & (d <= 250)
    names = w.dec_well_number.map(well_name).to_numpy()[i]
    named = np.where(s.well.to_numpy() == "", o.site, s.well.to_numpy())
    o["well"] = np.where(near, names, named)
    o.loc[near, "rock"] = w.depth_to_bedrock_feet_bgs.to_numpy()[i[near]]
    o.loc[near, "away"] = d[near]
    o["expert"] = usgs(np.log(o.f_usgs.where(o.f_usgs > 0)))
    holes = o[o.rock.notna()].sort_values(["away", "site"]).drop_duplicates("well")
    city_all = o.survey == CITY
    city, names = holes.survey == CITY, ["earlier", "landscape", "reading", "new"]
    up, ny = holes[~city].reset_index(drop=True), holes[city].reset_index(drop=True)
    seen = up[up.expert.notna()].reset_index(drop=True)
    fresh_up = up[~up.site.isin(REPEATS)].reset_index(drop=True)
    worst = (fresh_up.earlier - np.log(fresh_up.rock + 3)).abs().sort_values(ascending=False).index
    true = o[~o.site.isin(REPEATS)]
    out = {
        "peaks_all": peak_scores(true),  # the planned main score, repeats removed
        "peaks_upstate": peak_scores(true[true.survey != CITY]),
        "peaks_new_york_city": peak_scores(o[o.survey == CITY]),
        "depth_upstate": depth_scores(fresh_up, names),
        "depth_upstate_without_2_worst": depth_scores(
            fresh_up.drop(worst[:2]).reset_index(drop=True), names
        ),
        "depth_upstate_with_expert_peak": depth_scores(
            seen[~seen.site.isin(REPEATS)].reset_index(drop=True), names + ["expert"]
        ),
        "depth_new_york_city": depth_scores(ny, names),
        "depth_new_york_city_any_station_per_well": any_station(o[city_all & o.rock.notna()], names),
        "as_planned_with_the_two_repeats": {
            "peaks_all": peak_scores(o),
            "depth_upstate": depth_scores(up, names),
        },
    }
    (OUT / "depth.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    step = {"develop": develop, "freeze": freeze, "score": score}
    prepare(sys.argv[2]) if sys.argv[1] == "prepare" else step[sys.argv[1]]()
