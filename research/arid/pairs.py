"""Question 4: can a language model, given the same facts in words, pick the stronger of two wells?

python pairs.py make dev 100     pilot on development wells
python pairs.py make sealed 300  the planned test (only after predictions are locked)
python pairs.py score dev        compare the readers' picks with a saved model prediction
Cards carry no coordinates, place names or unit names. The key stays outside the readers' folder."""

import json
import sys

import numpy as np
import pandas as pd

import features
import recipes
from common import CACHE
from units import clean

DIR = CACHE / "pairs"
DIR.mkdir(exist_ok=True)


def describe(i, f, units):
    g = lambda c: float(f.at[i, c])
    code = f.at[i, "geo_unit100k"]
    u = units.get(code)
    lines = []
    lines.append(
        f"Terrain: elevation {g('elev'):.0f} m; slope {100 * g('slope'):.1f}%; stands {g('tpi1k'):+.0f} m relative to mean ground within 1 km and "
        f"{g('w_tpi10'):+.0f} m relative to the mean within 10 km; relief within 3 km {g('sd3k'):.0f} m (standard deviation); "
        f"{g('hy_hand_s10'):.0f} m above and {np.expm1(g('hy_dist_s10')):.0f} m from the nearest stream line draining over 10 km2; "
        f"{g('hy_hand_s1000'):.0f} m above and {np.expm1(g('hy_dist_s1000')) / 1000:.1f} km from the nearest major drainage line (over 1,000 km2); "
        f"upstream area at the site 10^{g('hy_acc') + np.log10(8100):.1f} m2; higher ground (100 m above) lies {np.expm1(g('w_upland100_m')) / 1000:.0f} km away; coast {np.expm1(g('w_coast_m')) / 1000:.0f} km away."
    )
    if u is not None:
        lines.append(f"Mapped rock at the surface ({u['age'] or 'age not given'}): {clean(u['description']) or 'no description'}")
        if u["cover_description"]:
            lines.append(f"Thin cover mapped over it: {clean(u['cover_description'])}")
    lines.append(
        f"Within 1 km the mapped ground is {100 * g('share_sand_1k'):.0f}% sand or alluvium, {100 * g('share_clay_1k'):.0f}% clay or mud, "
        f"{100 * g('share_carb_1k'):.0f}% carbonate, {100 * g('share_sedrock_1k'):.0f}% hard sedimentary rock, {100 * g('share_cryst_1k'):.0f}% crystalline rock (classes overlap). "
        f"Nearest mapped fault {g('geo_fault_m') / 1000:.1f} km. Stacked sedimentary basins beneath: {g('geo_nbasin'):.0f}. "
        f"{'Inside' if g('geo_gab_in') > 0 else 'Outside'} a large artesian basin."
    )
    lines.append(
        f"Airborne geophysics: potassium {g('gp_k_1k'):.1f}%, thorium {g('gp_th_1k'):.0f} ppm, uranium {g('gp_u_1k'):.1f} ppm; "
        f"magnetic texture within 5 km {g('gp_tmi_sd5k'):.0f} nT; Bouguer gravity {g('gp_boug'):.0f} mGal, gradient {g('gp_boug_grad'):.1f} mGal/km; "
        f"weathering intensity {g('gp_wii_1k'):.1f} on a 1 (fresh rock) to 6 (deeply weathered) scale."
    )
    lines.append(
        f"Climate and soil: rain {g('cl_a_rain_mm'):.0f} mm a year, aridity index {g('cl_a_aridity'):.2f}; soil at 1 to 2 m is {g('cl_a_clay_pct_1k'):.0f}% clay and {g('cl_a_sand_pct_1k'):.0f}% sand."
    )
    return "\n".join(lines).replace("nan", "unknown")


def make(role, n):
    pos = pd.read_pickle(CACHE / "positions.pkl")
    out = pd.read_pickle(CACHE / f"{role}.pkl")
    out = out[out.flow.notna()]
    w = pos.loc[out.index]
    dry = recipes.drylands(w.index)
    w, flow = w[dry], out.flow[dry]
    f = features.table(["shape", "streams", "wide", "geo05", "geology", "geophysics", "climate"]).loc[w.index]
    u = pd.read_csv(CACHE / "geology/units.csv", dtype=str).fillna("")
    u = u[u["map"] == "sa_100k"].drop_duplicates("unit_code").set_index("unit_code")
    units = {k: v for k, v in u[["age", "description", "cover_description"]].to_dict("index").items()}
    rng = np.random.default_rng(42 if role == "sealed" else 7)
    squares = w.square.value_counts()
    squares = squares[squares >= 10]
    rows, tries = [], 0
    while len(rows) < n and tries < 200000:
        tries += 1
        s = rng.choice(squares.index.to_numpy(), p=(squares / squares.sum()).to_numpy())
        a, b = rng.choice(w.index[w.square == s].to_numpy(), 2, replace=False)
        d = np.hypot(w.x[a] - w.x[b], w.y[a] - w.y[b])
        fa, fb = flow[a], flow[b]
        if d < 2000 or max(fa, fb) < 3 * max(min(fa, fb), 0.01) or fa == fb:
            continue
        rows.append((a, b))
    key, text = [], ["pair,site,facts"]
    cards = []
    for k, (a, b) in enumerate(rows):
        key.append({"pair": k + 1, "A": int(a), "B": int(b), "stronger": "A" if flow[a] > flow[b] else "B"})
        cards.append(f"## Pair {k + 1}\n\n**Site A**\n{describe(a, f, units)}\n\n**Site B**\n{describe(b, f, units)}\n")
    (CACHE / f"pairs_key_{role}.json").write_text(json.dumps(key))
    per = 50
    for j in range(0, len(cards), per):
        (DIR / f"{role}_cards_{j // per}.md").write_text("\n".join(cards[j : j + per]))
    print(len(rows), "pairs,", tries, "draws")


def score(role, model):
    key = pd.DataFrame(json.loads((CACHE / f"pairs_key_{role}.json").read_text())).set_index("pair")
    picks = pd.concat([pd.read_csv(p).assign(reader=p.stem.split("_")[2]) for p in sorted(DIR.glob(f"{role}_picks_*.csv"))])
    picks["right"] = picks.pick.str.strip().str.upper() == key.stronger.reindex(picks.pair).to_numpy()
    print("readers:", picks.groupby("reader").right.agg(["mean", "size"]).round(3).to_dict("index"))
    if model:
        p = pd.Series(np.load(CACHE / model) if model.endswith(".npy") else pd.read_pickle(CACHE / model))
        if model.endswith(".npy"):
            from develop import data

            p.index = data()[0].index
        m = np.where(p.reindex(key.A).to_numpy() > p.reindex(key.B).to_numpy(), "A", "B")
        key["model_right"] = m == key.stronger
        print("model on the same pairs:", round(float(key.model_right.mean()), 3), len(key))
        both = picks.groupby("pair").right.mean().reindex(key.index)
        print("readers averaged per pair:", round(float(both.mean()), 3), "pairs read", int(both.notna().sum()))
        for conf in (1, 2, 3):
            if "confidence" in picks:
                k = picks.confidence >= conf
                print(f"  confidence >= {conf}: {picks.right[k].mean():.3f} of {k.sum()}")


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(sys.argv[2], int(sys.argv[3]))
    else:
        score(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)


def singles(role="dev", squares=30, per=20, seed=5, tag="s"):
    """Cards for single wells, grouped by square, for a 0 to 10 prospect score."""
    pos = pd.read_pickle(CACHE / "positions.pkl")
    out = pd.read_pickle(CACHE / f"{role}.pkl")
    w = pos.loc[out.index[out.flow.notna()]]
    w = w[recipes.drylands(w.index)]
    f = features.table(["shape", "streams", "wide", "geo05", "geology", "geophysics", "climate"]).loc[w.index]
    u = pd.read_csv(CACHE / "geology/units.csv", dtype=str).fillna("")
    u = u[u["map"] == "sa_100k"].drop_duplicates("unit_code").set_index("unit_code")
    units = u[["age", "description", "cover_description"]].to_dict("index")
    rng = np.random.default_rng(seed)
    big = w.square.value_counts()
    big = big[big >= per]
    chosen = rng.choice(big.index.to_numpy(), min(squares, len(big)), replace=False)
    ids = np.concatenate([rng.choice(w.index[w.square == s].to_numpy(), per, replace=False) for s in chosen])
    ids = rng.permutation(ids)
    key = pd.DataFrame({"card": np.arange(1, len(ids) + 1), "well": ids})
    key.to_csv(CACHE / f"singles_key_{tag}.csv", index=False)
    for j in range(0, len(ids), 100):
        text = [f"## Site {k + 1}\n{describe(i, f, units)}\n" for k, i in enumerate(ids[j : j + 100], start=j)]
        (DIR / f"{tag}_cards_{j // 100}.md").write_text("\n".join(text))
    print(len(ids), "cards")
