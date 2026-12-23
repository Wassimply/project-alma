"""Draw results/groundwater/landscape/findings.png from the scored results. No positions are shown."""

import json

import matplotlib

from common import OUT

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COBALT, GREY, INK = "#2E3AE8", "#8A8F98", "#1B1D22"


def ranges(ax, rows, line, label, digits):
    for y, (name, point, (low, high), colour) in enumerate(reversed(rows)):
        ax.plot([low, high], [y, y], color=colour, lw=2, solid_capstyle="round")
        ax.plot(point, y, "o", ms=9, color=colour, mec="white", mew=2)
        ax.annotate(f"{point:.{digits}f}", (point, y), (0, 9), textcoords="offset points", ha="center")
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)])
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.axvline(line, color=GREY, lw=1, ls=":")
    name = "guessing" if line else "no gain"
    ax.annotate(name, (line, -0.5), (4, 0), textcoords="offset points", color=GREY, fontsize=9)
    ax.set_xlabel(label)
    ax.grid(axis="x", color="#ECEDEF")
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)


flow = json.loads((OUT / "flow.json").read_text())
score, checks = flow["ranked_correctly"], flow["checks"]
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.edgecolor": "#C9CCD1"})
fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.1), width_ratios=[1, 1.05])
ranges(
    a,
    [
        ("Earlier recipe", *score["earlier"], GREY),
        ("Terrain, geology, drainage", *score["no_satellite"], COBALT),
        ("Same, plus satellite images", *score["new"], COBALT),
    ],
    50,
    "Well pairs ranked correctly by flow, %",
    1,
)
a.set_title("Flow: a small gain across 3,016 wells", loc="left", fontsize=12)


def gain(name, key):
    return name, *checks[key]["gain"], COBALT


ranges(
    b,
    [
        ("All 3,016 wells", *flow["gain_over_earlier"]["new"], COBALT),
        gain("2,072 flows ALMA never held", "flows_never_held_by_alma"),
        gain("Without Orange, half of all pairs", "without_orange"),
    ],
    0,
    "Gain over the earlier recipe, percentage points",
    1,
)
b.set_title("The gain holds in the main checks", loc="left", fontsize=12)
fig.text(0.008, 0.01, "Lines show 95% ranges. New York State wells left out of all training and tuning.", color=GREY, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1), w_pad=3)
fig.savefig(OUT / "findings.png", dpi=160)
