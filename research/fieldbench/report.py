"""Draw the two study figures from aggregate outputs. No network or model required."""

import base64
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "data/cache/round8/mpl"))
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = ROOT / "results/groundwater/fieldbench"
B = "#2E3AE8"
INK = "#171818"
GREY = "#646666"
RULE = "#E8E8E8"
LIGHT = "#F2F3F6"
mpl.rcParams.update(
    {"font.family": "DejaVu Sans", "figure.facecolor": "white", "axes.facecolor": "white"}
)


def data(name):
    return json.loads((OUT / (name + ".json")).read_text())


def page(title, sub, number, height=9.5):
    fig = plt.figure(figsize=(11, height), dpi=160)

    def label(x, y, s, size=10, color=INK, bold=False, ha="left", mono=False):
        fig.text(
            x,
            y,
            s,
            fontsize=size,
            color=color,
            fontweight="bold" if bold else "normal",
            ha=ha,
            va="center",
            fontfamily="DejaVu Sans Mono" if mono else "DejaVu Sans",
        )

    label(0.055, 0.953, "A L M A     /     GROUNDWATER RESEARCH", 10, B, True, mono=True)
    label(0.947, 0.953, "08     /     " + number, 10, GREY, ha="right", mono=True)
    label(0.052, 0.89, title, 23, INK, True)
    label(0.055, 0.842, sub, 11, GREY)
    return fig, label


def selections():
    a = data("benchmarks")
    k = data("kenya")["status"]["methods"]
    q = a["maysan"]["methods"]
    bag = a["bagoue"]["methods"]
    c = data("challenge")["electrical"]["positive_groups"]["methods"]
    fig, text = page(
        "Which sites made the shortlist?",
        "Each method got the same number of picks within each group. The outcome differs by study.",
        "01",
    )
    groups = [
        (
            "01   Bagoué, Côte d’Ivoire",
            "Reported flow above zero",
            [
                ("Rock class", bag["rock_class"]),
                ("Anomaly width only", c["width"]),
                ("Six electrical features", bag["electrical"]),
            ],
            "Locations were masked. The simple width rule matched the trained model in this archive.",
        ),
        (
            "02   Northern Kenya",
            "Reported yield versus dry status",
            [("Low terrain rule", k["relative_low"]), ("Australian terrain model", k["australia"])],
            "The gain was 6.2 per 100 picks. The 95% interval runs from −3.3 to +15.9 across 22 areas.",
        ),
        (
            "03   Maysan, Iraq",
            "TDS at or below 2,000 mg/L",
            [
                ("Five nearby wells", q["nearby_5"]),
                ("Terrain and Sentinel-2", q["map_satellite"]),
                ("Existing well depth", q["depth"]),
            ],
            "Depth led this sample. The advantage was uncertain and weakened after excluding flagged tests.",
        ),
    ]
    for i, (heading, tag, rows, note) in enumerate(groups):
        y = [0.762, 0.509, 0.297][i]
        fig.add_artist(mpl.lines.Line2D([0.055, 0.946], [y + 0.037, y + 0.037], lw=0.8, color=RULE))
        text(0.055, y, heading, 13, INK, True)
        text(0.945, y, tag, 10, GREY, ha="right")
        for j, (name, row) in enumerate(rows):
            r = y - 0.051 - j * 0.041
            text(0.055, r, name, 10.5)
            col = GREY if j == 0 else B
            for x, color in [(1, LIGHT), (row["wins"] / row["selected"], col)]:
                fig.add_artist(
                    mpl.patches.Rectangle(
                        (0.355, r - 0.009),
                        0.465 * x,
                        0.018,
                        transform=fig.transFigure,
                        facecolor=color,
                        linewidth=0,
                    )
                )
            text(0.945, r, f"{row['wins']} / {row['selected']}", 11, col, True, "right", True)
        text(0.055, r - 0.045, note, 9.6, GREY)
    fig.add_artist(mpl.lines.Line2D([0.055, 0.946], [0.069, 0.069], lw=0.8, color=RULE))
    text(
        0.055,
        0.038,
        "Retrospective study    /    Bar length shows successes as a share of picks. Full methods in the study report.",
        9,
        GREY,
    )
    fig.savefig(OUT / "shortlists.png", dpi=160)
    plt.close(fig)


def recordings():
    a = data("astra/summary")["madagascar"]
    more = data("astra/tracks")
    a.update({k: more[k] for k in ("axes_600", "axes_1200")})
    frame = pd.read_csv(OUT / "astra/madagascar.csv")
    fig, text = page(
        "Can AI read the same signal in two forms?",
        "Jangany, Madagascar    /    38 three-axis recordings    /    200 samples per second",
        "02",
        7,
    )
    text(0.055, 0.742, "Agreement with published resonance picks", 12, INK, True)
    text(0.055, 0.698, "Count within 20% of the reference frequency", 9.5, GREY)
    rows = [
        ("Audio · 10 min", "audio_hz"),
        ("3 tracks · 10 min", "axes_600"),
        ("3 tracks · 20 min", "axes_1200"),
        ("H/V plot · 10 min", "curve_hz"),
        ("Peak · 10 min", "peak_600"),
        ("Peak · 20 min", "peak_1200"),
    ]
    for i, (name, key) in enumerate(rows):
        n = a[key]["within_20pct"]
        y = 0.629 - i * 0.065
        col = B if i < 4 else GREY
        text(0.055, y, name, 10.3)
        for j in range(38):
            fig.add_artist(
                mpl.patches.Rectangle(
                    (0.24 + (j % 19) * 0.011, y + 0.004 - (j // 19) * 0.021),
                    0.008,
                    0.016,
                    transform=fig.transFigure,
                    facecolor=col if j < n else RULE,
                    linewidth=0,
                )
            )
        text(0.525, y, f"{n:2} / 38", 10.5, col, True, "right", True)
    text(0.59, 0.742, "Repeatability between halves", 12, INK, True)
    text(0.59, 0.698, "Median absolute difference in log H/V", 9.5, GREY)
    ax = fig.add_axes([0.64, 0.293, 0.29, 0.36])
    vals = frame[["drift_250", "drift_600", "drift_1200"]].to_numpy()
    ax.plot(range(3), vals.T, color="#D4D6DD", lw=0.7, zorder=1)
    ax.plot(range(3), np.median(vals, axis=0), lw=2.4, color=B, marker="o")
    ax.set_xticks([0, 1, 2], ["4m 10s", "10m", "20m"])
    ax.set_ylim(bottom=0)
    ax.tick_params(axis="both", labelsize=8.5, colors=GREY, length=0, pad=6)
    ax.spines[["top", "left", "right"]].set_visible(False)
    ax.spines["bottom"].set_color(RULE)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=RULE, lw=0.6)
    text(0.59, 0.205, "Grey lines show sites. Blue shows the median.", 9.4, GREY)
    text(0.055, 0.205, "Blue shows Astra. Grey shows the numerical maximum.", 9.4, GREY)
    fig.add_artist(mpl.lines.Line2D([0.055, 0.946], [0.155, 0.155], lw=0.8, color=RULE))
    text(
        0.055,
        0.112,
        "The two halves agreed more closely at 35 of 38 stations with the longer window.",
        11.5,
        INK,
        True,
    )
    text(
        0.055,
        0.063,
        "The reference comes from the same traces. This tests resonance measurement. Groundwater outcomes remain unverified.",
        9.2,
        GREY,
    )
    fig.savefig(OUT / "recordings.png", dpi=160)
    plt.close(fig)


def build_html():
    def scenario(name, baseline, candidate, result, caveat):
        return [name, baseline, candidate, result["reference_wins"], result["wins"], caveat]

    study = data("benchmarks")
    options = [
        scenario(
            "Kenya · yield",
            "The low terrain rule",
            "the imported terrain model",
            data("kenya")["status"]["methods"]["australia"],
            "The 95% interval spans a loss of 3.3 to a gain of 15.9 per 100 picks. Uncertain well status adds more risk.",
        ),
        scenario(
            "Iraq · test existing wells",
            "Nearby wells",
            "existing well depth",
            study["maysan"]["methods"]["depth"],
            "The 95% interval spans a loss of 3.8 to a gain of 34.4 per 100 tests. Depth was selected after comparing several methods.",
        ),
        scenario(
            "Bagoué · rock vs electrical",
            "The rock model",
            "the electrical model",
            study["bagoue"]["methods"]["electrical"],
            "Coordinates are masked. The historical gain has no independent geographic validation.",
        ),
        scenario(
            "Bagoué · equal electrical evidence",
            "The width × magnitude rule",
            "the two-feature learner",
            data("challenge")["electrical"]["positive_groups"]["methods"]["grouped_learner"],
            "Both methods use the same survey. Any extra model expense would increase observed cost per success.",
        ),
    ]
    html = (Path(__file__).parent / "study.html").read_text()
    for key, path in [
        ("FONTDATA", ROOT / "public/fonts/Geist-Variable.woff2"),
        ("SHORTFIG", OUT / "shortlists.png"),
        ("RECFIG", OUT / "recordings.png"),
    ]:
        html = html.replace(key, base64.b64encode(path.read_bytes()).decode())
    license_text = (ROOT / "public/fonts/LICENSE.txt").read_text()
    ny = data("astra/transfer")["ny"]
    tr = data("astra/tracks")
    html = html.replace("NYPROM", str(ny["agree"]["prominence"]))
    html = html.replace("MGLOCAL", str(data("astra/transfer")["jangany"]["agree"]["interior"]))
    html = html.replace("NYCHART", str(ny["agree"]["curve_hz"])).replace(
        "NYAUDIO", str(ny["agree"]["audio_hz"])
    )
    html = html.replace("NYMAX", str(ny["agree"]["maximum"])).replace(
        "NYLOCAL", str(ny["agree"]["interior"])
    )
    for time in [600, 1200]:
        html = html.replace("TRACK" + str(time), str(tr[f"axes_{time}"]["within_20pct"]))
    html = html.replace("SCENARIOS", json.dumps(options, ensure_ascii=False))
    html = html.replace("</html>", f"<!-- Geist font licence\n{license_text}\n-->\n</html>")
    (OUT / "study-08.html").write_text(html)


if __name__ == "__main__":
    selections()
    recordings()
    build_html()
