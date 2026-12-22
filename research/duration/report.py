"""Aggregate-only figure and executed companion notebook."""

from catalog import ROOT, CACHE
import hashlib
import json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import nbformat as nb
from nbclient import NotebookClient

OUT = ROOT / "results/groundwater/duration"
BLUE = "#2E3AE8"
BLACK = "#171818"
GRAY = "#66676D"


def inputs():
    checks = {}
    for p in sorted(CACHE.iterdir()):
        if p.suffix not in (".zip", ".mseed", ".csv") and p.name != "tt.txt":
            continue
        with p.open("rb") as f:
            checks[p.name] = hashlib.file_digest(f, "sha256").hexdigest()
    (OUT / "sources.json").write_text(json.dumps(checks, indent=2) + "\n")


def load(name):
    return json.loads((OUT / (name + ".json")).read_text())


def figure():
    st = load("stability")
    results = load("summary")["by_area"]
    holdout = load("holdout")["scores"]
    fig = plt.figure(figsize=(12, 9.4), facecolor="white")

    def label(x, y, text, size=11, color=BLACK, bold=False):
        fig.text(
            x, y, text, fontsize=size, color=color, weight="bold" if bold else "normal"
        )

    label(0.035, 0.953, "A L M A    /    FIELD RESEARCH     03", 10, BLUE, True)
    label(0.035, 0.894, "What does a longer recording improve?", 24, BLACK, True)
    label(
        0.035,
        0.852,
        "Three Tunisian seismic stations tested repeatability. New York boreholes and wells tested prediction.",
        12,
        GRAY,
    )
    label(0.035, 0.782, "01    Repeatability in Tunisia", 14, BLACK, True)
    label(0.035, 0.75, "Lower differences between recordings are better.", 10, GRAY)
    ax = fig.add_axes([0.085, 0.496, 0.335, 0.216])
    for day in st["days"]:
        ax.plot(
            [0, 1, 2],
            [day[v] for v in ("250", "600", "1740")],
            color="#B2B7DB",
            linewidth=1.2,
            marker="o",
            ms=3,
        )
    vals = [np.median([d[v] for d in st["days"]]) for v in ("250", "600", "1740")]
    ax.plot([0, 1, 2], vals, color=BLUE, linewidth=3, marker="o", ms=7)
    ax.set_xticks([0, 1, 2], ["4m 10s", "10m", "29m"])
    ax.set_yticks([0, 0.05, 0.1, 0.15])
    ax.set_ylim(0, 0.155)
    ax.set_ylabel("Log H/V difference", fontsize=10)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#EEEEEE")
    ax.tick_params(length=0, pad=7, colors=GRAY)
    label(0.035, 0.419, "Each thin line is one station on one date.", 10, GRAY)
    label(0.035, 0.391, "Blue shows the median across nine station-days.", 10, BLUE)
    label(0.515, 0.782, "02    Astra with local examples", 14, BLACK, True)
    label(0.515, 0.75, "How often did the higher-flow well rank first?", 10, GRAY)

    def dots(ax, items, lo=20, hi=85):
        ax.axvline(50, color="#8E9096", ls=":", linewidth=1.3)
        for i, (_, v, c) in enumerate(items):
            ax.scatter(v, i, color=c, s=52)
            ax.text(
                v + 2.5 if v >= 50 else v - 2.5,
                i,
                f"{v:.1f}%",
                ha="left" if v >= 50 else "right",
                va="center",
                fontsize=10,
                color=c,
            )
        ax.set_yticks(range(len(items)), [s[0] for s in items])
        ax.set_ylim(len(items) - 0.45, -0.55)
        ax.set_xlim(lo, hi)
        ax.set_xticks([25, 50, 75], ["25%", "50%", "75%"])
        ax.tick_params(length=0, pad=7)
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#EEEEEE")

    chart = fig.add_axes([0.68, 0.496, 0.285, 0.216])
    dots(
        chart,
        [
            (
                region + "   " + length,
                100 * results[key]["local_" + t]["concordance"],
                color,
            )
            for region, key in [("Springville", "spring"), ("Oneonta", "oneonta")]
            for t, length, color in [("250", "4m 10s", GRAY), ("1740", "29m", BLUE)]
        ],
    )
    label(
        0.515,
        0.419,
        "Each comparison used the same test wells and six examples.",
        10,
        GRAY,
    )
    label(
        0.515,
        0.391,
        "The dotted line marks chance. Higher scores are better.",
        10,
        GRAY,
    )
    label(0.035, 0.324, "03    Independent New York tests", 14, BLACK, True)
    label(
        0.035,
        0.292,
        "The first row measures depth. The other rows measure flow. Each pair belongs to one survey.",
        10,
        GRAY,
    )
    scores = holdout["combined"]
    items = [
        (
            "Deeper bedrock   /   21 records",
            100 * load("audit")["combined"]["1740"]["concordance"],
            BLACK,
        )
    ]
    items += [
        (label_, scores[k]["concordance"] * 100, color)
        for label_, k, color in [
            ("Higher flow   /   maps only¹", "map_matched", GRAY),
            ("Higher flow   /   maps + 4m 10s depth estimate¹", "depth_250", BLUE),
            ("Higher flow   /   maps + 29m depth estimate¹", "depth_1740", BLUE),
            ("Higher flow   /   Astra audio only¹", "astra", BLUE),
        ]
    ]
    dots(fig.add_axes([0.375, 0.093, 0.59, 0.17]), items, 15, 93)
    label(
        0.035,
        0.023,
        "¹ 50 new sites. Nearby well flow can reflect well design and testing. This study does not establish water presence or salinity.",
        10,
        GRAY,
    )
    fig.savefig(OUT / "findings.png", dpi=175)
    plt.close(fig)


def notebook():
    api = [json.loads(p.read_text()) for p in OUT.glob("*_17*_*json")] + [
        json.loads(p.read_text()) for p in OUT.glob("*_250_*json")
    ]
    assert len(api) == 56
    print(
        "completed requests",
        len(api),
        "tokens",
        sum(r["usage"]["total_tokens"] for r in api),
    )
    d = nb.v4.new_notebook()
    md = nb.v4.new_markdown_cell
    code = nb.v4.new_code_cell
    d.cells = [
        md("""# ALMA · Recording duration, local examples and independent field tests
Offline inspection of measured results. [Study plan](../research/duration/PLAN.md) · [Methods, limits and reproduction](../research/duration/README.md). Running this notebook makes no API calls. The three targets have different units and different populations."""),
        code("""from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd
from IPython.display import Image, display
root=next(p for p in (Path.cwd(), *Path.cwd().parents) if (p/'results/groundwater/duration').is_dir())
folder=root/'results/groundwater/duration'
def load(k):
    return json.loads((folder/(k+'.json')).read_text())
display(Image(filename=str(folder/'findings.png'),width=960))"""),
        md("""## Repeated measurements at Tunisian stations
Within each clock hour, compare two adjacent half-hours. Each value is a station-day median of the median absolute difference across log H/V frequency bins. Lower is better. Rows are repeated observations at three locations. These stations have no well labels."""),
        code("""d=pd.DataFrame(load('stability')['days'])
d['drop_pct']=100*(1-d['1740']/d['250'])
display(d[['station','date','hour_pairs','250','600','1740','other_1740','drop_pct']].round(4))
print('Paired hours',d.hour_pairs.sum(),'Median relative drop',round(d.drop_pct.median(),1),'%')"""),
        md("""### Sensitivity check across dates
Compare the same clock time at the same station in different months. These paired windows reuse the same recordings."""),
        code("""repeats=load('repeats')
display(pd.DataFrame(repeats['comparisons']).round(3))
print('Median reduction across date pairs',round(repeats['median_reduction']*100,1),'%')"""),
        md("""## Can Astra order producing wells?
We averaged ranks for two presentation orders, skipped ties in observed flow and credited tied predictions with half a point. Within each of three test blocks per region we held query sites fixed, varying recording length and where the examples came from. These regions were studied before. The test pairs differ from notebook 08."""),
        code("""scores=load('summary')
display(pd.DataFrame({area:{k:v['concordance'] for k,v in data.items()} for area,data in scores['by_area'].items()}).round(4))
print('Duration gain, percentage points',round(100*scores['duration_gain'],2))
print('Local origin gain, percentage points',round(100*scores['local_gain'],2))
print('Met comparison threshold', scores['threshold_met'])"""),
        md("""## Can a resonance peak rank reported bedrock depths?
The comparison uses nearby reported depths with uncensored positive values, excluding inferred depths. Wells with measured depth are a different sample from the yield matches. Random_ge compares station rankings with 20,000 shuffled rankings within surveys and assumes exchangeability. Pairs share sites."""),
        code("""a=load('audit')
display(pd.DataFrame([{k:v for k,v in x.items() if k not in ('250','1740','exclusion_reasons')} | {'area':area} for area,x in a.items() if area!='combined']))
display(pd.DataFrame(a['combined']).T)"""),
        md("""## Four new discharge surveys
The model and label retrieval scripts are separate. The stored hash confirms that scoring used the same prediction file. Lower Fall Creek contributes the most pairs, so examine each survey as well as the pooled score. The matched map model and depth model use identical training wells. The constant-depth control replaces predicted depths with the training median."""),
        code("""h=load('holdout')
assert hashlib.sha256((folder/'frozen.json').read_bytes()).hexdigest()==h['prediction_sha256']
print(h['n'],'test wells,',h['reported_zero'],'reported zero flows')
display(pd.DataFrame({area:{k:v['concordance'] for k,v in data.items()} for area,data in h['scores'].items()}).round(4))
display(pd.DataFrame(h['scores']['combined']).T)
print('Met depth threshold',h['depth_gate_passed'])"""),
        md("""## Post hoc control
Keep the map features fixed and exchange inferred depths among sites within each survey. We checked both durations after seeing the results. A high fraction_ge means the observed pairing was often matched or beaten by shuffled depth estimates."""),
        code("""display(pd.DataFrame(load('shuffle')).T)"""),
    ]
    NotebookClient(d, kernel_name="python3", timeout=90).execute(cwd=str(ROOT))
    nb.write(d, ROOT / "notebooks/09_duration_and_transfer.ipynb")


if __name__ == "__main__":
    inputs()
    figure()
    notebook()
