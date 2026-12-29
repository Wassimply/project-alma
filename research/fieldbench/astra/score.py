"""Offline scoring for Study 08's API rerun. The primary run is never overwritten."""

import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from benchmark import SEED, comparison
from fetch import OUT, digest, verify
from instruments import MEDIA
from run import save
from sensors import madagascar, mismatch, pair_checks
from surveys import california

SAVE = OUT / "astra"


def load(name):
    return json.loads((SAVE / (name + ".json")).read_text())


def read_verified():
    subprocess.run(["node", str(HERE / "run.mjs"), "--verify"], check=True)
    plan = load("plan")
    rows = load("responses")["rows"]
    assert all(r["model"] == "gpt-6.3-astra" and r["service_tier"] == "default" for r in rows)
    assert digest(MEDIA / "index.csv") == plan["index"]
    info = {"model": plan["model"], "index": plan["index"], "request_plan": digest(SAVE / "plan.json")}
    single, doubles, curves = [], [], {}
    accounts = {}
    for r, t in zip(rows, plan["tasks"], strict=True):
        name, answer = r["task"], r["answer"]
        if name == "pair":
            doubles.append({"image": Path(r["file"]).stem, **answer})
        elif name == "curve":
            curves[t["source"]] = answer["score"] / 10
        else:
            single.append({"file": r["file"], **answer})
        u = r["usage"]
        assert not u["input_tokens_details"]["cache_write_tokens"]
        assert not u["input_tokens_details"]["cached_tokens"]
        a = accounts.setdefault(name, {"n": 0, "input": 0, "output": 0})
        a["n"] += 1
        a["input"] += u["input_tokens"]
        a["output"] += u["output_tokens"]
    assert (len(single), len(doubles), len(curves)) == (86, 48, 38)
    save(SAVE / "reader.json", {"info": info, "rows": single})
    save(SAVE / "pairs.json", dict(**info, rows=doubles))
    with (MEDIA / "index.csv").open() as f:
        stations = {r["idx"]: curves[r["file"]] for r in csv.DictReader(f) if r["task"] == "audio"}
    accounts["total"] = {
        key: sum(row[key] for row in accounts.values()) for key in ["n", "input", "output"]
    }
    for v in accounts.values():
        v["estimated_usd"] = (v["input"] * 8 + v["output"] * 40) / 1e6
    return stations, accounts


def contrast(a, b, blocks):
    """Resample whole units, preserving site pairing. No inference over new surveys."""
    x = np.asarray(a, float) - np.asarray(b, float)
    ids, inv = np.unique(blocks, return_inverse=True)
    n = np.bincount(inv)
    sums = np.bincount(inv, weights=x)
    rng = np.random.default_rng(SEED)
    ix = rng.integers(len(ids), size=(10000, len(ids)))
    boot = sums[ix].sum(1) / n[ix].sum(1)
    drop = (sums.sum() - sums) / (n.sum() - n)
    return {
        "units": len(ids),
        "n": len(x),
        "gain": x.mean(),
        "interval": np.quantile(boot, [0.025, 0.975]).tolist(),
        "leave_one": [drop.min(), drop.max()],
        "wins": int((x > 0).sum()),
        "ties": int((x == 0).sum()),
        "losses": int((x < 0).sum()),
    }


def seismic(curves):
    results = madagascar(SAVE)
    df = pd.read_csv(SAVE / "madagascar.csv")
    df["curve_hz"] = df.station.map(curves)
    old = pd.read_csv(OUT / "madagascar.csv")
    assert (old.station == df.station).all() and df.curve_hz.notna().all()
    np.testing.assert_array_equal(df.peak_600, old.peak_600)
    results["curve_hz"] = mismatch(df.processed_hz.values, df.curve_hz.values, df.line.values)
    ok = {
        key: (np.abs(df[key] / df.processed_hz - 1) <= 0.2)
        for key in ["peak_600", "curve_hz", "audio_hz"]
    }
    ok["archive"] = np.abs(old.audio_hz / df.processed_hz - 1) <= 0.2
    results["differences"] = {}
    for key, base in [
        ("curve_hz", "audio_hz"),
        ("curve_hz", "peak_600"),
        ("audio_hz", "peak_600"),
        ("audio_hz", "archive"),
    ]:
        results["differences"][key + "_vs_" + base] = contrast(ok[key], ok[base], df.line)
    results["by_line"] = (
        pd.DataFrame(ok).groupby(df.line).sum().assign(n=df.groupby("line").size()).to_dict("index")
    )
    df.to_csv(SAVE / "madagascar.csv", index=False, float_format="%.9g")
    return results


def paired():
    results = pair_checks(SAVE)
    t = pd.read_csv(SAVE / "pair_checks.csv")
    assert t.valid.all() and not t.tie.any()
    g = t.groupby("pair")
    assert (g.size() == 2).all() and (g.reversed.sum() == 1).all()
    x = g[["right", "centre_rule", "learner"]].mean()
    old = pd.read_csv(OUT / "pair_checks.csv").groupby("pair").right.mean()
    same = x.dropna(subset=["learner"])
    results.update(
        both_correct=int((x.right == 1).sum()),
        neither_correct=int((x.right == 0).sum()),
        disagree=int((x.right == 0.5).sum()),
        vs_centre=contrast(x.right, x.centre_rule, x.index),
        vs_archive=contrast(x.right, old, x.index),
        vs_learner=contrast(same.right, same.learner, same.index),
    )
    return results


def screen():
    _, e = california(SAVE)
    t = pd.read_csv(SAVE / "california_em.csv")
    orig = pd.read_csv(OUT / "california_em.csv")
    for col in orig:
        if "reader" not in col:
            pd.testing.assert_series_equal(t[col], orig[col])
    t = t[t.eligible]
    result = {}
    for name, ref in [
        ("reader", "centre_rule"),
        ("reader", "electrical"),
        ("electrical_reader", "electrical"),
        ("land_depth_electrical_reader", "land_depth_electrical"),
    ]:
        result[name + "_vs_" + ref] = comparison(
            t.outcome.to_numpy(),
            t[name + "_pick"].to_numpy(),
            t[ref + "_pick"].to_numpy(),
            t.area.to_numpy(),
        )
    e["contrasts"] = result
    return e


def main():
    verify()
    curves, accounts = read_verified()
    result = {
        "usage": accounts,
        "madagascar": seismic(curves),
        "california_em": screen(),
        "pair_checks": paired(),
    }
    result["integrity"] = {
        p.name: digest(p)
        for p in [
            HERE / "DESIGN.md",
            HERE / "run.mjs",
            HERE / "prepare.py",
            HERE / "score.py",
            SAVE / "plan.json",
            SAVE / "responses.json",
            SAVE / "reader.json",
            SAVE / "pairs.json",
            SAVE / "madagascar.csv",
            SAVE / "california_em.csv",
            SAVE / "pair_checks.csv",
        ]
    }
    save(SAVE / "summary.json", result)
    print("Results saved. No inference during scoring.")


if __name__ == "__main__":
    main()
