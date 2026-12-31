"""A leave-line-out check of two instruments at 35 matched Jangany stations.

Run with --verify for an offline audit on the checked-in aggregate results.
The refit also requires the Study 08 archive and generated media. Never calls an API.
"""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/round8"
BENCH = ROOT / "research/fieldbench"
AS = ROOT / "results/groundwater/fieldbench/astra"
DEST = ROOT / "results/groundwater/study09/jangany.json"
PROTOCOL = Path(__file__).with_suffix(".md")
SEED = 902023
SECONDS = (250, 600, 1200)
N_ROTATE = 2000
HYBRID = "hybrid_600"
REF = "training_median"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def provenance():
    files = [
        PROTOCOL,
        Path(__file__),
        BENCH / "sensors.py",
        BENCH / "instruments.py",
        BENCH / "astra/run.mjs",
        BENCH / "sources.json",
        AS / "madagascar.csv",
        AS / "responses.json",
        AS / "plan.json",
    ]
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in files}


def verified_astra():
    """Use the original --verify path to recheck payload bytes against saved response digests."""
    subprocess.run(["node", str(BENCH / "astra/run.mjs"), "--verify"], check=True)
    with (AS / "plan.json").open() as f:
        plan = json.load(f)
    with (AS / "responses.json").open() as f:
        responses = json.load(f)
    index_path = CACHE / "inputs/index.csv"
    if digest(index_path) != plan["index"] or responses["plan"] != digest(
        AS / "plan.json"
    ):
        raise ValueError("Unverified site links or request plan")
    index = pd.read_csv(index_path)
    stations = index[index.task == "audio"].set_index("file").idx.to_dict()
    out = {"curve": {}, "audio": {}}
    for task, response in zip(plan["tasks"], responses["rows"], strict=True):
        name = task["task"]
        if name not in out:
            continue
        if response["model"] != "gpt-6.3-astra" or response["task"] != name:
            raise ValueError("Model identity or task mismatch")
        site = stations[task.get("source", task["file"])]
        if site in out[name]:
            raise ValueError("Duplicate archived prediction")
        out[name][site] = response["answer"]["score"] / 10
    if set(out["curve"]) != set(out["audio"]) or len(out["curve"]) != 38:
        raise ValueError("Incomplete archived predictions")
    return out


def quality_signal(a, hz, fields):
    if [fields[f"CH{i}_ID"] for i in range(3)] != ["UD", "NS", "EW"]:
        raise ValueError("Signal axes do not match expected order")
    if hz != 200 or a.shape != (240000, 3) or not np.isfinite(a).all():
        raise ValueError("Invalid recording size, rate or signal")
    if np.any(np.ptp(a, axis=0) == 0) or len({x.tobytes() for x in a.T}) != 3:
        raise ValueError("Flat or duplicated axis")
    # Repeated extrema are a clipping screen, not proof of saturation.
    return int(
        max(
            (a == a.min(axis=0)).sum(axis=0).max(),
            (a == a.max(axis=0)).sum(axis=0).max(),
        )
    )


def target(logs):
    thickness, rho = logs[37:52], logs[52:67]
    bottom = np.cumsum(thickness)
    overlap = np.clip(
        np.minimum(40, bottom) - np.maximum(10, np.r_[0, bottom[:-1]]), 0, None
    )
    if (
        not np.isclose(overlap.sum(), 30)
        or not np.all(rho > 0)
        or (thickness < 0).any()
    ):
        raise ValueError("Electrical profile incomplete or invalid")
    return np.average(np.log(rho), weights=overlap)


def measurements():
    # Isolate legacy absolute imports from the newer scripts in this directory.
    sys.path.insert(0, str(BENCH))
    try:
        from instruments import as_audio, centered, named, raw
        from sensors import hv_curve
    finally:
        sys.path.pop(0)
    archive = CACHE / "madagascar.zip"
    entry = next(
        r
        for r in json.loads((BENCH / "sources.json").read_text())
        if r["file"] == archive.name
    )
    if digest(archive) != entry["sha256"]:
        raise ValueError("Archive hash mismatch")
    reader = verified_astra()
    media = (
        pd.read_csv(CACHE / "inputs/index.csv")
        .query("task == 'audio'")
        .set_index("idx")
        .file
    )
    audit = pd.read_csv(AS / "madagascar.csv").set_index("station")
    designs = {f"{typ}_{s}": [] for typ in ("curve", "peak") for s in SECONDS}
    designs.update(astra_audio_600=[], astra_plot_600=[])
    lines, y, seen, extrema = [], [], set(), []
    with zipfile.ZipFile(archive) as z:
        criteria = pd.read_csv(
            io.BytesIO(named(z, "criteria_report.csv")), index_col=0
        ).T
        criteria.index = criteria.index.str.split("conv").str[0]
        sites = pd.read_csv(io.BytesIO(named(z, "surveynames.csv"))).set_index("TEM")
        model = loadmat(io.BytesIO(named(z, ".mat")), variable_names=["model_end"])[
            "model_end"
        ].T
        if model.shape != (37, 68) or len(np.unique(model[:, 1:3], axis=0)) != len(
            model
        ):
            raise ValueError("Electrical model inventory differs")
        for file in sorted(
            n for n in z.namelist() if "/2-Raw_HVSR_Data/" in n and n.endswith(".SAF")
        ):
            site = Path(file).stem
            a, hz, meta = raw(z, file)
            extrema.append(quality_signal(a, hz, meta))
            signal_hash = hashlib.sha256(a.tobytes()).digest()
            if signal_hash in seen:
                raise ValueError("Duplicate waveform")
            seen.add(signal_hash)
            if hashlib.sha256(as_audio(a, hz)).hexdigest() + ".wav" != media[site]:
                raise ValueError("Waveform and archived model input disagree")
            xy = criteria.loc[site, ["East", "North"]].to_numpy(float)
            rows = model[np.all(model[:, 1:3] == xy, axis=1)]
            ok = site in sites.index and np.array_equal(
                xy, sites.loc[site].iloc[3:5].to_numpy()
            )
            row = audit.loc[site]
            if not (len(rows) == 1 and ok):
                if np.isfinite(row.resistivity_10_40):
                    raise ValueError("Unexpected missing pairing")
                continue
            y.append(target(rows[0]))
            np.testing.assert_allclose(np.exp(y[-1]), row.resistivity_10_40, rtol=1e-7)
            lines.append(site[:2])
            for s in SECONDS:
                f, curve = hv_curve(centered(a, hz * s), hz)
                if len(curve) != 240 or not np.isfinite(curve).all():
                    raise ValueError("Invalid H/V curve")
                peak = f[curve.argmax()]
                np.testing.assert_allclose(peak, row[f"peak_{s}"], rtol=1e-7)
                designs[f"curve_{s}"].append(curve)
                designs[f"peak_{s}"].append([np.log(peak)])
            for src, method in (
                ("audio", "astra_audio_600"),
                ("curve", "astra_plot_600"),
            ):
                value = reader[src][site]
                np.testing.assert_allclose(value, row[src + "_hz"])
                designs[method].append([np.log(value)])
    if len(seen) != 38 or len(y) != 35 or len(set(lines)) != 5:
        raise ValueError("Unexpected number of measurements")
    quality = {
        "waveforms": len(seen),
        "sampling_hz": 200,
        "samples_per_axis": 240000,
        "max_repeated_extrema": max(extrema),
        "electrical_models": len(model),
        "matched": len(y),
        "unmatched_waveforms": len(seen) - len(y),
        "lines": len(set(lines)),
        "archive_sha256": entry["sha256"],
        "archive_url": entry["url"],
        "verified_astra_records": sum(map(len, reader.values())),
        "used_astra_records": 2 * len(y),
        "new_calls": 0,
        "model": "gpt-6.3-astra",
    }
    return (
        np.array(y),
        np.array(lines),
        {k: np.array(v) for k, v in designs.items()},
        quality,
    )


def ridge_operator(x, lines):
    """Linear prediction weights for out-of-line ridge fits with fold-specific scaling."""
    x = np.asarray(x, float)
    if x.ndim != 2 or not np.isfinite(x).all() or len(np.unique(lines)) < 2:
        raise ValueError("Invalid design or line split")
    h = np.zeros((len(x), len(x)))
    for group in np.unique(lines):
        tr = np.flatnonzero(lines != group)
        te = np.flatnonzero(lines == group)
        mu, sd = x[tr].mean(0), x[tr].std(0)
        scaled = (x - mu) / np.where(sd > 1e-12, sd, 1)
        a, b = scaled[tr], scaled[te]
        gram = a @ a.T + x.shape[1] * np.eye(len(a))
        weights = np.linalg.solve(gram, a @ b.T).T
        h[np.ix_(te, tr)] = weights - weights.mean(axis=1, keepdims=True) + 1 / len(tr)
    return h


def rotations(lines, count=N_ROTATE):
    rng = np.random.default_rng(SEED)
    permutations = np.tile(np.arange(len(lines)), (count, 1))
    for g in np.unique(lines):
        idx = np.flatnonzero(lines == g)
        if len(idx) < 2:
            raise ValueError("Cannot rotate a singleton line")
        order = np.array([rng.permutation(idx) for _ in range(count)])
        permutations[np.arange(count)[:, None], order] = np.roll(order, 1, axis=1)
    return permutations


def rotated_errors(h, y, permutations):
    """Permuting within lines preserves every training mean and scale.

    Each refit's linear operator is P H P-transpose, with P the row permutation.
    No target from the test line enters a training fold.
    """
    matrices = h[permutations[:, :, None], permutations[:, None, :]]
    return np.abs(matrices @ y - y).mean(1)


def models(y, lines, designs):
    reference = np.array([np.median(y[lines != g]) for g in lines])
    ops = {name: ridge_operator(x, lines) for name, x in designs.items()}
    ops[HYBRID] = 0.5 * (ops["curve_600"] + ops["astra_plot_600"])
    errors = {REF: np.abs(y - reference)}
    errors.update({k: np.abs(v @ y - y) for k, v in ops.items()})
    return errors, ops


def run(y, lines, designs):
    errors, ops = models(y, lines, designs)
    perm = rotations(lines)
    groups = np.unique(lines)
    omitted = {}
    for g in groups:
        keep = lines != g
        omitted[g] = models(
            y[keep], lines[keep], {k: v[keep] for k, v in designs.items()}
        )[0]
    result = {}
    for name, err in errors.items():
        base = errors[REF]
        line_mae = [float(err[lines == g].mean()) for g in groups]
        rec = {
            "mae_log": float(err.mean()),
            "mae_equal_line": float(np.mean(line_mae)),
            "line_mae": line_mae,
            "lines_improved": int(
                sum(err[lines == g].mean() < base[lines == g].mean() for g in groups)
            ),
            "change_vs_median_pct": float(100 * (err.mean() / base.mean() - 1)),
            "change_omit_line_pct": [
                float(100 * (omitted[g][name].mean() / omitted[g][REF].mean() - 1))
                for g in groups
            ],
        }
        if name in ops:
            mis = rotated_errors(ops[name], y, perm)
            rec.update(
                rotated_median_mae=float(np.median(mis)),
                rotated_as_good_fraction=float(
                    (1 + (mis <= err.mean()).sum()) / (len(mis) + 1)
                ),
            )
        result[name] = rec
    return {
        "line_sizes": [int((lines == g).sum()) for g in groups],
        "methods": result,
        "rotation_seed": SEED,
        "rotations": N_ROTATE,
    }


def verify():
    r = json.loads(DEST.read_text())
    if r["inputs"] != provenance():
        raise ValueError("Source, response, protocol or script changed")
    sizes = r["line_sizes"]
    baseline = np.array(r["methods"][REF]["line_mae"])
    if sum(sizes) != 35 or len(sizes) != 5 or len(r["methods"]) != 10:
        raise ValueError("Unexpected comparison dimensions")
    for m in r["methods"].values():
        v = np.array(m["line_mae"])
        np.testing.assert_allclose(np.average(v, weights=sizes), m["mae_log"])
        np.testing.assert_allclose(v.mean(), m["mae_equal_line"])
        np.testing.assert_allclose(
            100
            * (np.average(v, weights=sizes) / np.average(baseline, weights=sizes) - 1),
            m["change_vs_median_pct"],
            atol=1e-9,
        )
        if int((v < baseline).sum()) != m["lines_improved"]:
            raise ValueError("Incorrect improvement count")
    print("Verified Jangany results from 35 stations on 5 survey lines")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    if not parser.parse_args().verify:
        y, lines, designs, qc = measurements()
        r = run(y, lines, designs)
        r.update(
            qc=qc,
            inputs=provenance(),
            primary="curve_600",
            endpoint="Natural log of 10-40 m resistivity estimate (ohm m)",
            status="One campaign. Exploratory instrument comparison. No water labels.",
        )
        DEST.parent.mkdir(exist_ok=True, parents=True)
        DEST.write_text(json.dumps(r, indent=2, allow_nan=False) + "\n")
    verify()


if __name__ == "__main__":
    main()
