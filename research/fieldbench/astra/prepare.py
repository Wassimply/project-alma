"""Build anonymous, hash-checked inputs from public measurements. No network."""

import csv
import hashlib
import io
import json
import os
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from fetch import CACHE, OUT, digest
from instruments import MEDIA, caldata, centered, raw, sections
from pairs import PROMPT, pair_card, pairs
from reader import TEXT
from sensors import hv_curve

os.environ.setdefault("MPLCONFIGDIR", str(CACHE / "mpl"))
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SAVE = OUT / "astra"
PLOT = (
    "A three-component station recorded ten minutes of ground velocity. The graph shows "
    "the median horizontal-to-vertical spectral ratio by frequency on a log frequency axis. "
    "Estimate the main physical resonance peak. Use the most prominent sustained horizontal "
    "amplification, discounting narrow spikes and edge effects. Output the physical peak "
    "between 1 and 40 Hz in tenths of a Hz as integer score (10 to 400)."
)


def chart(signal, hz):
    f, loghv = hv_curve(centered(signal, 600 * hz), hz)
    fig, ax = plt.subplots(figsize=(8, 4), dpi=128)
    ax.set_xscale("log")
    ax.set_xlim(1, 40)
    ax.set_ylim(bottom=0, top=np.exp(loghv).max() * 1.1)
    ax.set_axisbelow(True)
    ax.grid(color="#e5e5e5")
    ticks = [1, 1.5, 2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 40]
    ax.set_xticks(ticks, list(map(str, ticks)))
    ax.set(xlabel="Frequency (Hz)", ylabel="Horizontal / vertical")
    ax.plot(f, np.exp(loghv), lw=1.8, color="#253cdc")
    fig.tight_layout()
    b = io.BytesIO()
    fig.savefig(b, format="png", metadata={"Software": "ALMA"})
    plt.close(fig)
    return b.getvalue()


def put(payload):
    key = hashlib.sha256(payload).hexdigest() + ".png"
    (MEDIA / key).write_bytes(payload)
    return key


def main():
    design = json.loads((OUT / "design.json").read_text())
    for f in [OUT / "reader.json", OUT / "pairs.json", MEDIA / "index.csv"]:
        assert digest(f) == design[f.name]
    old = json.loads((OUT / "reader.json").read_text())
    oldp = json.loads((OUT / "pairs.json").read_text())
    assert old["info"]["prompts"] == TEXT and oldp["prompt"] == PROMPT
    with (MEDIA / "index.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    tasks = [{"task": r["task"], "file": r["file"]} for r in rows]
    assert {r["file"] for r in old["rows"]} == {r["file"] for r in tasks}
    wells = caldata()
    linked = sections(wells)
    cards = list(pairs(wells.iloc[[m[0] for m in linked]]))
    for i, (a, b) in enumerate(cards + [(y, x) for x, y in cards]):
        key = put(pair_card(linked[a][-1], linked[b][-1]))
        assert key == oldp["rows"][i]["image"] + ".png"
        tasks.append({"task": "pair", "file": key})
    # Plot order follows the anonymous audio order. No reference table is opened.
    with zipfile.ZipFile(CACHE / "madagascar.zip") as z:
        files = {Path(k).stem: k for k in z.namelist() if "/2-Raw_HVSR_Data/" in k and k.endswith(".SAF")}
        for r in rows:
            if r["task"] != "audio":
                continue
            sig, hz, _ = raw(z, files[r["idx"]])
            tasks.append({"task": "curve", "file": put(chart(sig, hz)), "source": r["file"]})
    assert len(tasks) == len({t["file"] for t in tasks}) == 172
    assert all(digest(MEDIA / t["file"]) == Path(t["file"]).stem for t in tasks)
    v = {
        "model": "gpt-6.3-astra",
        "effort": "medium",
        "max_output_tokens": 4096,
        "design": digest(HERE / "DESIGN.md"),
        "index": design["index.csv"],
        "prompts": {**TEXT, "pair": PROMPT, "curve": PLOT},
        "tasks": tasks,
    }
    SAVE.mkdir(parents=True, exist_ok=True)
    p = SAVE / "plan.json"
    if p.exists() and v != json.loads(p.read_text()):
        raise ValueError("Input drift. Check source files and software versions.")
    p.write_text(json.dumps(v, indent=2) + "\n")
    print("Verified", len(tasks), "inputs.", digest(p))


if __name__ == "__main__":
    main()
