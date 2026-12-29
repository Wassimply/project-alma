"""Check separate synchronized axes against the concatenated ten-minute input."""

import csv
import io
import subprocess
import sys
import wave
import zipfile
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fetch import CACHE, digest
from instruments import MEDIA, centered, raw
from prepare import HERE, SAVE, TEXT
from run import save
from score import contrast, load
from sensors import mismatch


def tracks(y):
    y = y - y.mean(axis=0)
    pcm = np.rint(32000 * y / np.abs(y).max()).astype("<i2")
    parts = []
    for axis in pcm.T:
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
            w.writeframes(axis.tobytes())
        blob = buf.getvalue()
        key = sha256(blob).hexdigest() + ".wav"
        (MEDIA / key).write_bytes(blob)
        parts.append(key)
    return parts


def prepare():
    info = load("plan")
    assert digest(MEDIA / "index.csv") == info["index"]
    with (MEDIA / "index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["task"] == "audio"]
    tasks = []
    prompts = {}
    with zipfile.ZipFile(CACHE / "madagascar.zip") as z:
        files = {Path(k).stem: k for k in z.namelist() if "/2-Raw_HVSR_Data/" in k and k.endswith(".SAF")}
        for r in rows:
            y, hz, _ = raw(z, files[r["idx"]])
            assert hz == 200 and len(y) == 1200 * hz
            for sec in [600, 1200]:
                key = f"axes_{sec}"
                prompts[key] = TEXT["audio"].replace(
                    "First vertical, then north, then east, each 7.5 seconds.",
                    f"Three separate synchronized tracks starting at the same instant. First vertical, then north, then east, each {sec / 80:g} seconds.",
                )
                names = tracks(centered(y, hz * sec))
                if sec == 600:
                    assert (
                        bytes(8000).join((MEDIA / k).read_bytes()[44:] for k in names)
                        == (MEDIA / r["file"]).read_bytes()[44:]
                    )
                tasks.append({"task": key, "file": names[0], "tracks": names, "source": r["file"]})
    assert len({f for r in tasks for f in r["tracks"]}) == 228
    v = {k: info[k] for k in ("model", "effort", "index", "max_output_tokens")}
    v.update(design=digest(HERE / "TRACKS.md"), prompts=prompts, tasks=tasks)
    p = SAVE / "tracks_plan.json"
    if p.exists() and v != load("tracks_plan"):
        raise ValueError("Track input drift")
    save(p, v)
    print(len(tasks), digest(p))


def score():
    subprocess.run(["node", str(HERE / "run.mjs"), "--tracks", "--verify"], check=True)
    plan = load("tracks_plan")
    assert digest(MEDIA / "index.csv") == plan["index"]
    rows = load("tracks_responses")["rows"]
    assert all(r["model"] == "gpt-6.3-astra" and r["service_tier"] == "default" for r in rows)
    details = [r["usage"]["input_tokens_details"] for r in rows]
    assert all(
        d["cached_tokens"] == 0 and d["cache_write_tokens_details"]["ttl_12h_tokens"] == 0
        for d in details
    )
    writes = sum(d["cache_write_tokens"] for d in details)
    inp = sum(r["usage"]["input_tokens"] for r in rows)
    out = sum(r["usage"]["output_tokens"] for r in rows)
    result = {
        "usage": {
            "n": len(rows),
            "input": inp,
            "output": out,
            "cache_write_30m": writes,
            "estimated_usd": ((inp - writes) * 8 + writes * 10 + out * 40) / 1e6,
        }
    }
    with (MEDIA / "index.csv").open() as f:
        ix = {r["file"]: r["idx"] for r in csv.DictReader(f)}
    df = pd.read_csv(SAVE / "madagascar.csv")[
        ["station", "line", "processed_hz", "audio_hz", "curve_hz", "peak_600", "peak_1200"]
    ]
    for key in plan["prompts"]:
        v = {
            ix[t["source"]]: r["answer"]["score"] / 10
            for t, r in zip(plan["tasks"], rows, strict=True)
            if t["task"] == key
        }
        df[key] = df.station.map(v)
        assert df[key].notna().all() and len(v) == 38
        result[key] = mismatch(df.processed_hz.to_numpy(), df[key].to_numpy(), df.line.to_numpy())

        def ok(k):
            return (df[k] / df.processed_hz - 1).abs() <= 0.2

        result[key]["vs_sequential"] = contrast(ok(key), ok("audio_hz"), df.line)
    df.to_csv(SAVE / "tracks.csv", index=False)
    result["integrity"] = {
        p.name: digest(p)
        for p in [
            HERE / "TRACKS.md",
            HERE / "tracks.py",
            SAVE / "tracks_plan.json",
            SAVE / "tracks_responses.json",
            SAVE / "tracks.csv",
        ]
    }
    save(SAVE / "tracks.json", result)
    print(result["axes_600"]["within_20pct"], result["axes_1200"]["within_20pct"])


if __name__ == "__main__":
    {"prepare": prepare, "score": score}[sys.argv[1]]()
