"""Reconcile KNUST's tables. Only the VES-derived layers and map values enter prompts."""

import json
import re
import sys

import numpy as np
from pypdf import PdfReader

from .common import CACHE, HERE, SEED, check, digest, rivers, terrain, write

READER = CACHE / "reader"
# One-based table positions, E to A and F to B. Zero is no matching community.
LINKS = [
    [
        17,
        3,
        10,
        1,
        28,
        24,
        20,
        25,
        23,
        4,
        2,
        30,
        15,
        13,
        32,
        27,
        14,
        29,
        0,
        21,
        26,
        19,
        22,
        16,
        9,
        7,
        6,
        5,
        31,
        33,
        11,
        12,
        18,
    ],
    [8, 6, 15, 11, 12, 7, 4, 5, 2, 16, 1, 9, 14, 3, 13, 10],
]


def tables():
    check("ghana")
    book = PdfReader(CACHE / "gh.pdf")

    def page(i):
        return book.pages[i - 1].extract_text(extraction_mode="layout")

    data = []
    for group, links in enumerate(LINKS):
        ves = np.array(
            [
                list(map(float, line.split()[-7:-2]))
                for line in page(77 + group).splitlines()
                if re.search(r"(?:\s+\d+(?:\.\d+)?){7}\s*$", line)
            ]
        )
        # Restore three degree-minute values broken across lines in appendix B.
        text = page(63 + group).replace("⁰", "°").replace("44..600", "44.600")
        details = []
        pending = None
        for line in text.splitlines():
            matches = re.findall(r"(\d+)°(\d+\.\d+)", line)
            if not matches:
                continue
            if len(matches) == 1 and len(line.split()) == 1:
                pending = matches[0]
                continue
            if pending:
                matches = sorted([*matches, pending], key=lambda t: -int(t[0]))
                pending = None
            assert len(matches) == 2
            y, x = [int(d) + float(m) / 60 for d, m in matches]
            details.append((-x, y, float(line.split()[-1])))
        assert len(ves) == len(details) == len(links) == len(set(links))
        for idx, (link, row) in enumerate(zip(links, ves), 1):
            x, y, output = details[link - 1] if link else (np.nan,) * 3
            issue = "ok"
            if not link:
                issue = "no counterpart"
            elif output != row[0]:
                issue = "rate mismatch"
            elif not (10.6 < y < 11.15 and -0.6 < x < 0):
                issue = "outlying position"
            data.append((group, idx, x, y, issue, *row))
    assert [(a, b, c) for a, b, _, _, c, *_ in data if c != "ok"] == [
        (0, 15, "outlying position"),
        (0, 19, "no counterpart"),
        (0, 30, "rate mismatch"),
    ]
    return data


def inputs():
    rows = tables()
    good = [row for row in rows if row[4] == "ok"]
    loc = np.array([r[2:4] for r in good])
    assert len(set(map(tuple, loc))) == len(loc) == 46
    values = np.array([r[5:] for r in good])
    maps = np.column_stack([terrain(loc, True), rivers(loc)])
    return (
        np.array([r[0] for r in good]),
        np.array([r[1] for r in good]),
        loc,
        maps,
        values[:, 1:],
        values[:, 0],
    )


def chart(row):
    from hashlib import sha256
    from io import BytesIO

    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    r2, r3, h2, h3 = row
    f = Figure(figsize=(6, 4), dpi=110, layout="constrained")
    FigureCanvasAgg(f)
    ax = f.subplots()
    for i, (r, h, c) in enumerate([(r2, h2, "#303434"), (r3, h3, "#2e3ae8")]):
        ax.plot([1, r], [i, i], color=c, lw=3)
        ax.scatter(r, i, color=c, s=62)
        ax.annotate(
            f"{r:g}",
            (r, i),
            xytext=(7, 4),
            textcoords="offset points",
            color=c,
            fontsize=12,
        )
    ax.set(
        xscale="log",
        xlim=(1, 950),
        ylim=(1.6, -0.6),
        yticks=[0, 1],
        yticklabels=[f"Layer 2\n{h2:g} m thick", f"Layer 3\n{h3:g} m thick"],
        xlabel="Minimum apparent resistivity (Ω m) • log scale",
        title="Vertical electrical sounding • interpreted layers",
    )
    ax.grid(which="major", axis="x", alpha=0.25)
    b = BytesIO()
    f.savefig(b, format="png", metadata={"Software": "ALMA"})
    blob = b.getvalue()
    key = sha256(blob).hexdigest()
    (READER / (key + ".png")).write_bytes(blob)
    return key


def prepare():
    _, _, _, maps, ves, _ = inputs()
    READER.mkdir(parents=True, exist_ok=True)
    order = np.random.default_rng(SEED).permutation(len(ves))
    images = [chart(v) for v in ves]
    fingerprints = {}
    for mode in ("profile", "landscape"):
        tasks = []
        for i in order:
            m = maps[i]
            facts = "Only the interpreted electrical profile is available."
            if mode == "landscape":
                facts = f"Additional terrain context: elevation {m[0]:.0f} m, height relative to local mean {m[8]:+.1f} m within ~450 m, elevation SD {m[12]:.1f} m within ~1.5 km, maximum upstream cell count within +/- one 15 arcsecond cell {np.expm1(m[-2]):.0f}."
            tasks.append(dict(image=images[i], facts=facts))
        plan = dict(
            model="gpt-6.3-astra",
            pilot=mode,
            design=digest(HERE / "PROTOCOL.md"),
            prompt="Estimate the probability p (0 to 1) that a borehole in a seasonally dry, fractured rock setting reaches at least 60 litres/minute during an initial airlift test. It was sited by a survey crew. A local interpretation treats layer 3 as the prospective fracture zone. Use only supplied evidence, allowing for ambiguity. Do not identify the source or site. Return a probability even if uncertain. Set valid=false only if the chart cannot be read.",
            tasks=tasks,
        )
        write(READER / (mode + ".json"), plan)
        fingerprints[mode] = digest(READER / (mode + ".json"))
    lock = HERE / "reader_hashes.json"
    if lock.exists() and json.loads(lock.read_text()) != fingerprints:
        raise ValueError("Inputs changed")
    if not lock.exists():
        write(lock, fingerprints)
    print("Locked", len(tasks), "anonymous profiles, two conditions", images[0])


if __name__ == "__main__":
    if "--prepare" in sys.argv:
        prepare()
    else:
        print(len(tables()), "table rows verified")
