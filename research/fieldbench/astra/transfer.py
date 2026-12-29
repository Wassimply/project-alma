"""New York test set and stronger numerical controls for both archives."""

import io
import json
import re
import subprocess
import sys
import wave
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fetch import CACHE, OUT, digest
from instruments import MEDIA, centered, raw
from prepare import HERE, PLOT, SAVE, TEXT, chart, put
from run import save
from scipy.signal import find_peaks
from score import contrast, load
from sensors import hv_curve

NY = CACHE.parent / "duration"
US = OUT.parent / "duration"
TRANS = CACHE / "ny_transfer.csv"
AUDIO = (
    TEXT["audio"]
    .replace("80 times", "125 times")
    .replace("7.5 seconds", "4.8 seconds")
    .replace("by 80", "by 125")
    .replace("320 Hz", "500 Hz")
)


def record(area, site):
    file = {
        "salmon": "FHVSRXX.zip",
        "fallcreek": "HVSR_LowerFallCreek_reports.zip",
        "newfield": "TMHVSRxx.zip",
        "enfield": site + ".zip",
    }[area]
    with zipfile.ZipFile(NY / file) as z:
        [k] = [
            f
            for f in z.namelist()
            if f.lower().endswith(".dat") and f.split("/")[-2].replace(" ", "").upper() == site
        ]
        head, rest = z.read(k).split(b"[mm/s]", 1)
        units, body = rest.split(b"\n", 1)
    assert re.search(rb"Sampling rate:\s+128 Hz", head)
    assert re.search(rb"NS\s+EW\s+Z\s+", head) and units.count(b"[mm/s]") == 2
    y = np.fromstring(body.decode("ascii"), sep=" ").reshape(-1, 3 + units.count(b"[g]"))[:, [2, 0, 1]]
    assert len(y) >= 1780 * 128 and np.isfinite(y).all() and (y.std(0) > 0).all()
    return y


def sound(y):
    v = centered(y, 600 * 128)
    v = v - v.mean(axis=0)
    v = np.rint(v / np.abs(v).max() * 32000).astype("<i2")
    b = io.BytesIO()
    with wave.open(b, "wb") as f:
        f.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        f.writeframes(bytes(8000).join(x.tobytes() for x in v.T))
    import hashlib

    fn = hashlib.sha256(b.getvalue()).hexdigest() + ".wav"
    (MEDIA / fn).write_bytes(b.getvalue())
    return fn


def prepare():
    src = json.loads((US / "sources.json").read_text())
    for k in src:
        if k.endswith(".zip") or k in ["enfield.csv", "newfield.csv", "fallcreek.csv", "salmon.csv"]:
            assert digest(NY / k) == src[k]
    audit = json.loads((US / "audit.json").read_text())
    verified = json.loads((NY / "verified.json").read_text())
    rows = []
    counts = {}
    for region, sites in sorted(verified.items()):
        assert len(sites) == audit[region]["valid_records"]
        table = pd.read_csv(
            NY / (region + ".csv"),
            skiprows=1 if region in ("enfield", "salmon") else 2,
            encoding="cp1252",
        )
        table.index = table.iloc[:, 1].str.replace(" ", "").str.upper()
        [col] = [c for c in table if "freq" in c.lower() or "f0" in c.lower()]
        count = {"audited": len(sites), "missing": 0, "outside": 0, "flat": 0, "retained": 0, "approx": 0}
        for site in sorted(sites):
            label = str(table.loc[site, col]).strip()
            if label in ("na", "nan", "--", ""):
                count["missing"] += 1
                continue
            m = re.fullmatch(r"(~?)(\d+(?:\.\d+)?)(?:\s*±\s*\d+(?:\.\d+)?)?", label)
            assert m, label
            ref = float(m[2])
            if not 1 <= ref <= 40:
                count["outside"] += 1
                continue
            y = record(region, site)
            if (np.ptp(centered(y, 600 * 128), axis=0) == 0).any():
                count["flat"] += 1
                continue
            approx = bool(m[1])
            count["approx"] += approx
            count["retained"] += 1
            rows.append(
                {
                    "region": region,
                    "site": site,
                    "reference": ref,
                    "approx": approx,
                    "audio": sound(y),
                    "curve": put(chart(y, 128)),
                }
            )
        counts[region] = count
        print(region, count, flush=True)
    assert sum(v["audited"] for v in counts.values()) == 142
    frame = pd.DataFrame(rows)
    frame.to_csv(TRANS, index=False)
    tasks = [{"task": k, "file": r[k]} for r in rows for k in ("audio", "curve")]
    assert len({t["file"] for t in tasks}) == len(tasks)
    plan = load("plan")
    info = {k: plan[k] for k in ["model", "effort", "max_output_tokens"]}
    info.update(
        design=digest(HERE / "TRANSFER.md"),
        index=digest(TRANS),
        counts=counts,
        prompts={"audio": AUDIO, "curve": PLOT},
        tasks=tasks,
    )
    p = SAVE / "transfer_plan.json"
    if p.exists() and info != load("transfer_plan"):
        raise ValueError("Transfer input drift")
    save(p, info)
    print(len(tasks), digest(p))


def controls(y, hz):
    f, h = hv_curve(centered(y, hz * 600), hz)
    loc, meta = find_peaks(h, prominence=0)
    idx = h.argmax()
    inside = loc[h[loc].argmax()] if len(loc) else idx
    prominent = loc[meta["prominences"].argmax()] if len(loc) else idx
    return {"maximum": f[idx], "interior": f[inside], "prominence": f[prominent]}


def stats(t):
    keys = ["audio_hz", "curve_hz", "maximum", "interior", "prominence"]
    err = t[keys].div(t.reference, axis=0)
    ok = (err - 1).abs() <= 0.2
    a = ok.groupby(t.region).sum()
    a["n"] = t.groupby("region").size()
    return {
        "n": len(t),
        "agree": ok.sum().to_dict(),
        "median_octaves": np.log2(err).abs().median().to_dict(),
        "by_area": a.to_dict("index"),
        "contrasts": {key: contrast(ok.curve_hz, ok[key], t.region) for key in keys if key != "curve_hz"},
    }


def score():
    subprocess.run(["node", str(HERE / "run.mjs"), "--transfer", "--verify"], check=True)
    plan = load("transfer_plan")
    assert digest(TRANS) == plan["index"]
    frame = pd.read_csv(TRANS)
    responses = load("transfer_responses")["rows"]
    assert all(r["model"] == "gpt-6.3-astra" and r["service_tier"] == "default" for r in responses)
    assert all(
        not r["usage"]["input_tokens_details"][k]
        for r in responses
        for k in ("cache_write_tokens", "cached_tokens")
    )
    inp = sum(r["usage"]["input_tokens"] for r in responses)
    out = sum(r["usage"]["output_tokens"] for r in responses)
    ans = {r["file"]: r["answer"]["score"] / 10 for r in responses}
    frame["audio_hz"] = frame.audio.map(ans)
    frame["curve_hz"] = frame.curve.map(ans)
    assert not frame.isna().any().any()
    t = frame.drop(columns=["site", "audio", "curve"])
    for i, r in frame.iterrows():
        for key, val in controls(record(r.region, r.site), 128).items():
            t.loc[i, key] = val
    t.to_csv(SAVE / "new_york.csv", index=False)
    m = pd.read_csv(SAVE / "madagascar.csv")
    with zipfile.ZipFile(CACHE / "madagascar.zip") as z:
        files = {Path(k).stem: k for k in z.namelist() if "/2-Raw_HVSR_Data/" in k and k.endswith(".SAF")}
        for i, r in m.iterrows():
            sig, hz, _ = raw(z, files[r.station])
            for key, val in controls(sig, hz).items():
                m.loc[i, key] = val
    np.testing.assert_allclose(m.maximum, m.peak_600)
    m = m.rename(columns={"line": "region", "processed_hz": "reference"})[
        ["region", "reference", "audio_hz", "curve_hz", "maximum", "interior", "prominence"]
    ]
    m.to_csv(SAVE / "jangany.csv", index=False)
    result = {
        "ny": stats(t),
        "exact": stats(t[~t.approx]),
        "jangany": stats(m),
        "usage": {
            "n": len(responses),
            "input": inp,
            "output": out,
            "estimated_usd": (inp * 8 + out * 40) / 1e6,
        },
        "integrity": {
            p.name: digest(p)
            for p in [
                HERE / "TRANSFER.md",
                HERE / "transfer.py",
                SAVE / "transfer_plan.json",
                SAVE / "transfer_responses.json",
                SAVE / "jangany.csv",
                SAVE / "new_york.csv",
            ]
        },
    }
    save(SAVE / "transfer.json", result)
    print(result["ny"]["agree"], result["jangany"]["agree"])


if __name__ == "__main__":
    {"prepare": prepare, "score": score}[sys.argv[1]]()
