"""Typeset the ALMA working paper from the saved, anonymous Study 10 exports."""

import json
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "results/groundwater/study10"
PAPER = ROOT / "output/pdf/ALMA-Study-10.pdf"
PAPER.parent.mkdir(exist_ok=True, parents=True)


def load(k):
    return json.loads((DATA / f"{k}.json").read_text())


g = load("ghana")
k = load("kenya")
q = load("monitoring")
audit = load("audit")
t = g["transfer"]
areas = list(t["districts"].values())
m = t["macro"]
a = k["spatial"]
repo = "https://github.com/Wassimply/project-alma"
gh = "https://ir.knust.edu.gh/server/api/core/bitstreams/2cfbf71f-e0fe-43bb-8899-65123fc22b14/content"
assert g["primary"] == 46 and round(m["resistivity"] * 100, 1) == 84.9
assert sum(d["scores"]["resistivity"]["cutoffs_lpm"]["60"]["hits"] for d in areas) == 12
assert (a["hits"]["expanded"], a["hits"]["terrain"]) == (68, 72)
assert audit["integrity"]["same_layer3_in_drill_log_and_ves"] == 33
W, H = A4
L = 48
R = W - L
A = R - L
blue = "#2E3AE8"
ink = "#171818"
gray = "#545761"
rule = "#DADCE3"
light = "#F5F6FA"
for name, weight in [("Body", 400), ("Bold", 620), ("Head", 520), ("Mono", 480)]:
    face = "GeistMono" if name == "Mono" else "Geist"
    f = Font(ROOT / "public/fonts" / f"{face}-Variable.woff2", recalcTimestamp=False)
    f.flavor = None
    instantiateVariableFont(f, {"wght": weight}, inplace=True)
    for item in f["name"].names:
        if item.nameID in (1, 4, 6, 16):
            item.string = "ALMA" + name
    buf = BytesIO()
    f.save(buf)
    buf.seek(0)
    pdfmetrics.registerFont(TTFont(name, buf))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold")
c = Canvas(str(PAPER), pagesize=A4, invariant=True, pageCompression=1)
c.setTitle("Can electrical surveys help rank borehole flow?")
c.setAuthor("Project ALMA")
c.setSubject("Working paper 10 • Ghana, Kenya and Iraq")


def text(x, y, s, size=10, font="Body", color=ink, right=False):
    w = pdfmetrics.stringWidth(s, font, size)
    assert 23 <= (x - w if right else x) and (x if right else x + w) <= W - 22, (
        s,
        x,
        w,
    )
    c.setFillColor(C(color))
    c.setFont(font, size)
    (c.drawRightString if right else c.drawString)(x, H - y, s)


def line(y, x=L, end=R, color=rule, width=0.6):
    c.setLineWidth(width)
    c.setStrokeColor(C(color))
    c.line(x, H - y, end, H - y)


def rect(x, y, w, h, color):
    c.setFillColor(C(color))
    c.rect(x, H - y - h, w, h, stroke=0, fill=1)


def para(y, s, size=11, w=A, x=L, lead=1.48, color=ink):
    p = Paragraph(
        s,
        ParagraphStyle(
            "regular",
            fontName="Body",
            fontSize=size,
            leading=lead * size,
            textColor=C(color),
        ),
    )
    height = p.wrap(w, H)[1]
    assert y + height < 779, (y, height, s)
    p.drawOn(c, x, H - y - height)
    return y + height


def section(y, s):
    text(L, y, s, 15.5, "Head")
    return y + 13


def head(n, label):
    c.bookmarkPage(f"p{n}")
    c.addOutlineEntry(label, f"p{n}")
    text(L, 43, "A L M A", 14, "Bold", blue)
    text(L + 86, 42, "OPEN WATER RESEARCH", 8.4, "Mono", gray)
    text(R, 42, "10    /    " + label.upper(), 8.5, "Mono", gray, True)
    line(58)
    line(787)
    text(
        L,
        807,
        "PROJECT ALMA    /    WORKING PAPER    /    31 DEC 2026",
        8,
        "Mono",
        gray,
    )
    text(R, 807, f"{n:02}   /   06", 8.5, "Mono", gray, True)


def title(s):
    text(L, 114, s, 26, "Head")


def table(y, cols, rows, xs, step=29):
    rect(L, y, A, 26, light)
    for i, (label, x) in enumerate(zip(cols, xs)):
        text(x, y + 17, label, 8.3, "Mono", gray, i > 0)
    y += 26
    for row in rows:
        for i, (label, x) in enumerate(zip(row, xs)):
            text(
                x, y + step * 0.64, label, 10.5, "Body" if not i else "Mono", ink, i > 0
            )
        y += step
        line(y)
    return y


def link(x, y, title, url):
    text(x, y, title, 9.3, "Head", blue)
    c.linkURL(
        url,
        (x, H - y - 3, x + pdfmetrics.stringWidth(title, "Head", 9.3), H - y + 10),
        relative=0,
        thickness=0,
    )


def end():
    c.showPage()


def pct(v):
    return f"{100 * v:.1f}%"


head(1, "Findings")
text(L, 114, "Can electrical surveys help", 33, "Head")
text(L, 154, "rank borehole flow?", 33, "Head")
text(
    L,
    188,
    "GHANA    /    KENYA    /    IRAQ                                      STUDY 10",
    9,
    "Mono",
    blue,
)
para(
    213,
    "In two districts of northern Ghana, a single measurement from an interpreted electrical survey gave the strongest ranking of initial borehole flow. We compared it with terrain, trained models and a multimodal AI reader on the same 46 wells.",
    12.2,
)
line(296)
text(L, 326, "How often did each method rank the higher-flow well first?", 13.1, "Head")
for i, (label, key) in enumerate(
    [
        ("Terrain and drainage", "map"),
        ("Astra on electrical plots", "profile"),
        ("Combined regression", "combined"),
        ("Electrical regression", "numeric"),
        ("Lower layer-3 resistivity", "resistivity"),
    ]
):
    y = 358 + i * 31
    text(L, y, label, 10.3)
    rect(L + 166, y - 9, 267, 10, light)
    rect(L + 166, y - 9, 267 * m[key], 10, blue if i == 4 else "#9FA6BE")
    text(R, y, pct(m[key]), 10.5, "Mono", blue if i == 4 else ink, True)
para(
    505,
    "Figure 1. Each district receives equal weight. Tied predictions earn half credit. A random order averages 50%. The 541 unequal-flow pairs share wells.",
    9.3,
    color=gray,
)
y = section(583, "What the shortlist would have captured")
y = para(
    y,
    "The top quarter by the simple electrical rule included 12 of 12 wells at or above 60 litres per minute. Map scores selected 4 of 12. All 46 wells already produced water, and airlift flow is a short test. These results cannot tell a community how likely a new borehole is to strike water or keep supplying it.",
)
para(
    y + 13,
    "The source study had already identified the relationship. Our contribution is the comparison with held-out district models and blinded AI readings. Independent pre-drilling measurements are the next test.",
    10.5,
    color=gray,
)
link(
    L, 754, "Code, notebooks and data provenance", repo + "/tree/main/research/study10"
)
end()

head(2, "Evidence")
title("Where the measurements came from")
y = para(
    141,
    "Albert Acheampong’s 2017 KNUST thesis reports electrical surveys and drilling records for 49 boreholes in Garu Tempane and Bawku West. The interpretation targets fractures in bedrock beneath weathered material. In these districts, lower apparent resistivity in that layer tended to accompany higher initial flow.",
)
y = table(
    y + 20,
    ["SOURCE TABLE", "ROWS", "USED", "ROLE"],
    [
        ["Garu Tempane · E linked to A", "33", "30", "Main comparison"],
        ["Bawku West · F linked to B", "16", "16", "Main comparison"],
        ["Electrical tables E and F", "49", "49", "Sensitivity only"],
    ],
    [L + 8, 322, 384, R - 8],
)
y = para(
    y + 15,
    "We matched community names, checked reported flow and used west longitudes following the text. One entry had no matching community, one listed both zero and 50 L/min, and one latitude lay far outside the cluster. We kept each out of the main sample.",
    10.6,
)
y = section(y + 39, "How independent is the electrical evidence?")
y = para(
    y,
    "The minimum apparent resistivity for layer 3 is identical in all 33 Garu rows across the drill-log and electrical tables. They may share the same underlying readings. The thesis also used drilling knowledge to identify which layer to study. We cannot establish when each interpretation became final.",
)
y = para(
    y + 11,
    "Bawku West’s appendix describes interpretation from electrical plots alone. The simple rule scored 85.3% there, on 16 producing wells from the same thesis. The second district provides a useful check within this source. An independent survey remains essential.",
)
y = section(y + 35, "What the reader could see")
y = para(
    y,
    "We redrew two interpreted layers per site with apparent resistivity and thickness on fixed axes. A second condition added elevation, local relief and drainage. GPT-6.3 Astra saw no locations, labels, examples or outcome fields. Prior exposure to published material cannot be ruled out.",
    10.5,
)
link(L, 753, "Acheampong (2017) · Methods and appendices A–F", gh)
end()

head(3, "Benchmark")
title("The same wells, eight rankings")
y = para(
    139,
    "We trained each regression on the other district. The simple rule required no fit. Astra estimated the chance of reaching 60 L/min. The hybrid averaged the percentile ranks of the electrical regression and the plot reader. Rows show pair ranking and the number reaching the flow threshold in 12 selections.",
    10.8,
)
names = [
    ("Lower layer-3 resistivity", "resistivity"),
    ("Electrical regression", "numeric"),
    ("Map + electrical regression", "combined"),
    ("Electrical + Astra ranks", "hybrid"),
    ("Astra · plot", "profile"),
    ("Astra · plot + landscape", "landscape"),
    ("Terrain + drainage", "map"),
    ("Map + shuffled electrical data", "scrambled"),
]


def row(label, key):
    s = [v["scores"][key] for v in areas]
    return [
        label,
        *[pct(v["concordance"]) for v in s],
        pct(m[key]),
        str(sum(v["cutoffs_lpm"]["60"]["hits"] for v in s)) + "/12",
    ]


y = table(
    y + 17,
    ["METHOD", "GARU", "BAWKU", "MEAN", "HITS"],
    [row(*r) for r in names],
    [L + 8, 310, 386, 465, R - 8],
    25,
)
y = para(
    y + 12,
    "Eight slots in Garu Tempane and four in Bawku West. A uniform draw would average 6.52 hits. The electrical rule selected 9 of 12 at 120 L/min. At the lower threshold of 1 m³/h, 43 of 46 candidates already qualified.",
    9.4,
    color=gray,
)
y = section(y + 36, "What changed with each input")
y = para(
    y,
    "Adding electrical data to the map regression raised mean concordance by 36.3 percentage points (paired site interval +24.0 to +48.8). Adding the plot reader to electrical ranks reduced it by 13.2 points (−22.8 to −4.8). The difference between numerical electrical regression and the single measurement was −0.5 points (−5.3 to +4.9).",
    10.6,
)
y = para(
    y + 10,
    "The simple rule scored 83.8% with all 49 rows and 84.6% after excluding both entries sharing one peg identifier. Local calibration across 26 withheld 5 km cells with a 1 km buffer gave 79.8% for electrical regression and 72.4% for the combined model.",
    10.6,
)
end()

head(4, "Site selection")
title("More map layers in northern Kenya")
y = para(
    139,
    "The Rural Focus inventories contain 1,414 rows. Requiring a unique location and positive recorded depth left 465 in Turkana. Of these, 260 reported yield, 40 carried a dry status and 165 remained unresolved. Only four explicitly described a dry hole. An operating status can change after drilling.",
)
y = section(y + 37, "A fixed budget in each area")
y = para(
    y,
    "We held out 50 km cells with a 2 km gap. Each cell with at least four resolved sites received a quarter of its sites rounded up. Across 22 such cells, 246 of 285 candidates already had positive reports. The expanded model included upstream drainage, rainfall, geology and mapped faults alongside terrain.",
    10.7,
)
y = table(
    y + 17,
    ["SELECTION METHOD", "POSITIVE PICKS", "BRIER SCORE"],
    [
        [
            s,
            str(a["hits"][key]) + "/81",
            f"{a['all_resolved_brier'][key]:.3f}" if key != "low" else "—",
        ]
        for s, key in [
            ("Lower local terrain", "low"),
            ("Position alone", "position"),
            ("Terrain model", "terrain"),
            ("Expanded map", "expanded"),
        ]
    ],
    [L + 8, 385, R - 8],
    25,
)
y = para(
    y + 12,
    "Brier scores use all 300 resolved records. Lower is better. The expanded model changed 38 picks and lost four hits, or −4.9 per 100 slots (cell interval −12.5 to 0). That gives no positive spending allowance for extra layers under this comparison.",
    10.4,
)
y = section(y + 35, "How incomplete records change the decision")
y = para(
    y,
    "Keeping unresolved candidates gave 123 slots. Depending on the missing outcomes, the expanded model could lose 25 or gain 22 hits. Shared picks cancel. Restricting negatives to the four explicit dry holes left both learned methods at 67 of 67, offering little discrimination.",
    10.5,
)
para(
    y + 10,
    "Marsabit lacked recorded positive depth. An exploratory comparison dropping that rule in both counties gave 20 versus 21 positive picks in Marsabit and 113 versus 117 in Turkana for expanded versus terrain. The planned county comparison remains unavailable.",
    10.5,
)
end()

head(5, "Water quality")
title("The value of an earlier sample")
y = para(
    139,
    "At wells already in use, the question changes. How well can a team anticipate the next electrical conductivity measurement? We compared the same site’s preceding reading with the median of other sites in the preceding campaign. Neither method sees the later campaign.",
    11.4,
)
y = table(
    y + 20,
    ["FOLLOW-UP", "VISITS", "OTHER SITES", "SAME SITE"],
    [
        [
            label,
            str(q[key]["visits"]),
            f"{q[key]['others']['mae']:.0f}",
            f"{q[key]['previous']['mae']:.0f}",
        ]
        for label, key in [
            ("Lodwar · Kenya", "lodwar"),
            ("Lodwar · depth check", "lodwar_depth_check"),
            ("Mosul · Iraq", "mosul"),
        ]
    ],
    [L + 8, 302, 424, R - 8],
)
y = para(
    y + 12,
    "Mean absolute error in µS/cm. Lower is better. The second row removes four inconsistencies in reported depth from the first row.",
    9.5,
    color=gray,
)
y = section(y + 36, "Lodwar · 55 matched sites")
y = para(
    y,
    "We linked May 2018 and February 2019 records by exact name and type. Reusing the earlier field reading reduced average error by 634 µS/cm (site interval 285 to 1,047). All six sites above 3,000 µS/cm remained above it. The comparison median missed all six. This threshold is an analytical screen. Potability needs separate testing.",
    10.8,
)
y = para(
    y + 10,
    "Only three of 26 electrical soundings lay within 100 m of a recorded water sample. Distance alone does not establish a match to the same well or layer. We kept those measurements separate.",
    10.8,
)
y = section(y + 35, "Mosul · eight wells over four campaigns")
y = para(
    y,
    "We evaluated three transitions across the winters and summers of 2022 and 2023. Reusing the preceding value saved 239 µS/cm on average. The interval spans a loss of 47 to a gain of 597. The 24 comparisons share eight wells. Twenty stayed on the same side of the research threshold.",
    10.8,
)
para(
    y + 12,
    "These tests concern monitoring at returning sites. They cannot establish salinity at an unvisited location.",
    10.6,
    color=gray,
)
end()

head(6, "Replication")
title("What would change our decision?")
y = para(
    141,
    "Before a new drilling campaign, record the hydrogeologist’s order of sites, the intended use and flow, the depth ceiling and expected costs. Archive the raw electrical curves and the layer interpretation before any drilling. Give an independent reader the same data and keep both rankings fixed.",
    11.2,
)
y = para(
    y + 10,
    "Follow every attempted site, including relocations and failed holes. Separate water encounter, initial flow, sustained pump yield, conductivity and cost per qualifying source. Compare equal budgets. Estimate gains separately for new regions and locally calibrated models.",
    11.2,
)
y = para(
    y + 10,
    "The Turkana Batch 2 schedule contains 25 proposed holes. Two share a map reference pending field verification. We scored zero as completed attempts. A schedule cannot establish outcomes.",
    10.6,
)
y = section(y + 36, "Methods and uncertainty")
y = para(
    y,
    "Ghana used ridge regression on log flow, penalty 10, with scaling learned on the training district. Numerical electrical features were the logs of resistivity and thickness in layers 2 and 3. Kenya used 192 extremely randomized trees, minimum leaf 3 and 80% of features per split. Terrain summaries spanned four scales. HydroSHEDS upstream counts and CHIRPS climatology describe landscape context.",
    10.4,
)
y = para(
    y + 10,
    "Intervals are the 2.5th and 97.5th percentiles of 5,000 resamples of scored sites within Ghanaian districts, whole Kenyan cells or complete site histories. They condition on fitted predictions and omit new-region, interpretation and model-fit uncertainty. Two districts and one retrospective source cannot establish generalization.",
    10.4,
)
y = section(y + 36, "Open materials and primary sources")
for i, (label, url) in enumerate(
    [
        (
            "Analysis plan · commit 4faf014",
            repo + "/blob/4faf014/research/study10/PROTOCOL.md",
        ),
        (
            "Study 10 · reproducible notebook",
            repo + "/blob/main/notebooks/19_study10_benchmark.ipynb",
        ),
        ("KNUST · Ghana electrical soundings", gh),
        (
            "UNESCO · northern Kenya inventory",
            "https://ihp-wins.unesco.org/dataset/604aca33-10ba-40b9-8949-ffabdf1ed4c8",
        ),
        (
            "Tanui et al. · Lodwar water chemistry",
            "https://doi.org/10.5287/ora-dpbmr2yyr",
        ),
        ("Mosul · Sustainability 18, 603", "https://doi.org/10.3390/su18020603"),
        (
            "Turkana · Batch 2 schedule",
            json.loads((Path(__file__).parent / "sources.json").read_text())[
                "batch.pdf"
            ]["url"],
        ),
        ("All data, credits and method changes", repo + "/tree/main/research/study10"),
    ]
):
    link(L + 254 * (i % 2), y + 9 + 23 * (i // 2), label, url)
assert y + 78 < 780
end()
c.save()
