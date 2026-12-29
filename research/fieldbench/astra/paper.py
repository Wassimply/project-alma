"""Typeset the Study 08 working paper from anonymous results. Run at repository root."""

import csv
import json
import math
import sys
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

sys.path.insert(0, str(Path("evals").resolve()))
from mark import mark

D = Path("results/groundwater/fieldbench/astra")
dest = Path("docs/study-08.pdf")
web = "https://wassimply.github.io/project-alma/study-08.html"
repo = "https://github.com/Wassimply/project-alma/"
blue, ink, gray, rule, cloud = "#2E3AE8", "#171818", "#5B5E64", "#E0E2E9", "#F3F5F9"
W, H = A4
L = 46
R = W - L
T = R - L
title = "How multimodal AI reads ground vibrations"


def load(name):
    return json.loads((D / (name + ".json")).read_text())


s = load("summary")
x = load("transfer")
m = x["jangany"]
n = x["ny"]
trk = load("tracks")
q = s["pair_checks"]
ca = s["california_em"]["methods"]
v = load("review")
usage = [s["usage"]["total"], x["usage"], trk["usage"]]
calls = sum(r["n"] for r in usage)
cost = sum(r["estimated_usd"] for r in usage)
assert calls == 492 and m["n"] == 38 and n["n"] == 122 and q["both_correct"] == 16

for name, weight in [("Body", 400), ("Bold", 620), ("Head", 550), ("Mono", 455)]:
    face = "GeistMono" if name == "Mono" else "Geist"
    font = Font("public/fonts/" + face + "-Variable.woff2", recalcTimestamp=False)
    font.flavor = None
    instantiateVariableFont(font, {"wght": weight}, inplace=True)
    for item in font["name"].names:
        if item.nameID in (1, 4, 6, 16):
            item.string = "ALMA" + name
    buf = BytesIO()
    font.save(buf)
    buf.seek(0)
    pdfmetrics.registerFont(TTFont(name, buf))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold")
c = Canvas(str(dest), pagesize=A4, invariant=True)
c.setTitle(title)
c.setAuthor("Project ALMA")
c.setSubject("Ground resonance and groundwater salinity in public geophysical surveys")
c.setCreator("Project ALMA research series")


def text(x, y, t, size=10, face="Body", color=ink, end=False):
    width = pdfmetrics.stringWidth(t, face, size)
    assert x - width >= 15 if end else x + width < W - 14, (t, x, width)
    c.setFont(face, size)
    c.setFillColor(HexColor(color))
    (c.drawRightString if end else c.drawString)(x, H - y, t)


def line(y, x1=L, x2=R, color=rule):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(0.55)
    c.line(x1, H - y, x2, H - y)


def rect(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - h, w, h, fill=1, stroke=0)


def para(t, sz=10.7, lead=15.3, gap=10, face="Body", color=ink):
    global y
    style = ParagraphStyle(
        "p", fontName=face, fontSize=sz, leading=lead, textColor=HexColor(color), splitLongWords=False
    )
    p = Paragraph(t, style)
    _, h = p.wrap(T, 1000)
    p.drawOn(c, L, H - y - h)
    y += h + gap


def sub(t):
    global y
    y += 5
    para(t, 14, 17, 6, "Bold")


def small(t):
    para(t, 9.2, 13, 10, "Body", gray)


def tag(label):
    global y
    text(L, y + 10, label, 9.1, "Mono", blue)
    y += 22


def page(i, label, heading):
    global y
    if i > 1:
        print("page", i - 1, round(y))
        assert y < 784
        c.showPage()
    c.bookmarkPage("p" + str(i))
    c.addOutlineEntry(heading, "p" + str(i))
    mark(c, L, H - 48, 17)
    text(L + 23, 46, "A L M A", 12, "Bold")
    text(L + 100, 45, "OPEN RESEARCH    /    WATER SECURITY IN MENA", 8.4, "Mono", gray)
    text(R, 45, "STUDY 08", 9.3, "Mono", blue, True)
    line(62)
    y = 79
    tag(label)
    para(
        heading.replace("reads ground", "reads<br/>ground"),
        30 if i == 1 else 24,
        33 if i == 1 else 28,
        12,
        "Head",
    )
    line(788)
    text(L, 807, "Project ALMA   /   Working paper   /   29 December 2026", 8.6, "Body", gray)
    text(R, 807, f"{i:02d}  /  05", 8.8, "Mono", gray, True)
    c.linkURL(web, (L, H - 816, L + 260, H - 790), relative=0)


def table(rows, ends, h=23):
    global y
    for i, row in enumerate(rows):
        if i == 0:
            rect(L, y, T, h, cloud)
        for j, val in enumerate(row):
            face = "Bold" if i == 0 else ("Body" if j == 0 else "Mono")
            size = 9.1 if i == 0 else 9.5
            px = L + 7 if not j else L + ends[j - 1] - 6
            space = ends[0] - 14 if not j else ends[j - 1] - (ends[j - 2] if j > 1 else 0) - 10
            if j > 1:
                assert pdfmetrics.stringWidth(val, face, size) < space, (val, space)
            text(px, y + h / 2 + 3.5, val, size, face, gray if not i else ink, j > 0)
        y += h
        line(y)
    y += 10


def bars():
    global y
    text(L, y + 10, "Within 20% of the reported peak", 10, "Bold")
    text(L + 305, y + 10, "Madagascar", 9.4, "Bold", gray, True)
    text(R, y + 10, "New York", 9.4, "Bold", gray, True)
    y += 19
    line(y)
    for name, key in [
        ("Astra on audio", "audio_hz"),
        ("Highest value", "maximum"),
        ("Highest interior peak", "interior"),
        ("Peak prominence", "prominence"),
        ("Astra on H/V plot", "curve_hz"),
    ]:
        t = blue if key == "curve_hz" else ink
        text(L, y + 16, name, 9.6, "Bold" if t == blue else "Body", t)
        for offset, data in [(132, m), (327, n)]:
            z = data["agree"][key]
            rect(L + offset, y + 9, 112, 7, cloud)
            rect(L + offset, y + 9, 112 * z / data["n"], 7, blue if t == blue else "#848B99")
            text(L + offset + 173, y + 16, f"{z}/{data['n']}", 9.5, "Mono", t, True)
        y += 24
    line(y)
    y += 10


page(1, "WORKING PAPER    /    GEOPHYSICAL INTERPRETATION", title)
para(
    "Audio and frequency plots from 160 stations, with a separate test of groundwater salinity at 48 California wells",
    13,
    17.8,
    14,
    "Body",
    gray,
)
tag("ABSTRACT")
para(
    "Can the way we present a recording change what a multimodal model can measure? We asked GPT-6.3 Astra to estimate ground resonance from the same ten minutes of motion in two forms. One request contained the three recorded axes as accelerated audio. Another showed the horizontal-to-vertical spectral ratio (H/V), a curve computed from those measurements."
)
para(
    "In Madagascar the plot reader recovered 33 of 38 reported frequencies within 20%, compared with three from audio. Across four New York surveys the corresponding counts were 104 and 14 of 122. A numerical rule based on peak prominence recovered 34 and 99. The advantage of presenting a processed curve persisted across regions. The relative performance of AI and the numerical rule varied by survey."
)
bars()
small(
    "Figure 1. Each bar covers all eligible stations in its region. Ten-minute windows are matched within stations. The two interior rules were added after inspecting Madagascar and before scoring New York."
)
sub("What this changes for ALMA")
para(
    "A field recorder should preserve all three axes so that a frequency plot can be computed and checked. The results support testing a second reading of difficult curves. The reference frequencies describe ground response. A successful match cannot tell a community whether drilling will yield usable water."
)
para(
    "In a separate electrical test Astra chose the lower-salinity well in 16 of 24 pairs. It missed all three qualifying wells in a fixed shortlist. Relative ranking and screening against a threshold require separate evaluation."
)
small(
    f'<a color="{blue}" href="{web}">Interactive results</a>     /     <a color="{blue}" href="{repo}blob/main/notebooks/12_field_benchmarks.ipynb">Executed notebook</a>     /     <a color="{blue}" href="{repo}tree/main/research/fieldbench/astra">Methods and code</a>'
)

page(2, "01    /    MEASUREMENTS AND METHODS", "One recording, two inputs")
para(
    "A seismometer records motion along three axes. Contrasts in subsurface materials can amplify particular frequencies. The H/V method compares the two horizontal components with the vertical one to help interpret geological structure [1-3]. We tested agreement with published interpretations of the same signals."
)
sub("Audio")
para(
    "At Jangany we used the 38 distinct raw files in the archive [1]. File headers and sample counts give 20 minutes per axis at 200 Hz. We took the central ten minutes, removed the mean of each axis, applied one common gain and encoded 16-bit mono WAV at 16 kHz. Playback was 80 times faster in Madagascar and 125 times faster for the 128 Hz USGS recordings [4-7]."
)
para(
    "The first request for each station played vertical, north and east in order with 0.25 s gaps. Additional Jangany requests provided separate WAV files with the same start time. We checked that the ten-minute samples matched exactly. Separate inputs preserve alignment in the files. Synchronization inside the model is unknown."
)
sub("Frequency plot")
para(
    "We divided each interval into 20-second windows, removed their means and discarded the loudest 15% by energy. We applied a Hann taper, interpolated Fourier amplitudes to 240 log-spaced frequencies from 1 to 40 Hz and smoothed each axis with a Gaussian of width three grid steps. We divided the root mean square horizontal amplitude by the vertical amplitude and took the median log ratio across windows."
)
tag("FIGURE 2    /    JANGANY    /    STATION L1_03")
data = list(csv.DictReader((D / "example.csv").open()))
x0 = L + 20
width = T - 36


def px(hz):
    return x0 + width * math.log(hz) / math.log(40)


def py(hv):
    return H - y - 114 + hv * 30


for tick in [1, 2, 3]:
    line(H - py(tick), x0, x0 + width)
    text(L + 9, H - py(tick) + 3, str(tick), 8, "Mono", gray, True)
for hz in [1, 2, 4, 8, 12, 20, 30, 40]:
    text(px(hz) + 4, y + 128, str(hz), 8, "Mono", gray, True)
rect(px(8.87785 * 0.8), y + 5, px(8.87785 * 1.2) - px(8.87785 * 0.8), 109, "#E9ECFF")
path = c.beginPath()
for i, row in enumerate(data):
    (path.lineTo if i else path.moveTo)(px(float(row["frequency"])), py(float(row["hv"])))
c.setStrokeColor(HexColor(blue))
c.setLineWidth(1.6)
c.drawPath(path, stroke=1)
text(x0, y + 14, "H/V", 8.6, "Mono", gray)
text(R, y + 128, "Hz", 7.3, "Mono", gray, True)
y += 140
small(
    "The shaded acceptance band around 8.88 Hz was added for this paper. Astra chose 7.6 Hz from the plot. The highest value lay at the 40 Hz boundary. The prominence rule chose 7.55 Hz. This example was selected to illustrate an edge error. Source adapted from Vergnano [1], CC BY 4.0."
)
para(
    "Astra received a single unannotated graph, with no coordinate, reference answer or previous conversation. Both formats asked for a peak in tenths of a hertz. These workflows differ in signal processing as well as presentation. The experiment cannot isolate a general advantage of vision over hearing."
)

page(3, "02    /    VALIDATION ACROSS SURVEYS", "Does the result travel?")
para(
    "After examining Jangany, we fixed the comparison for four USGS surveys previously used by ALMA for other questions. Of 142 recordings that passed the earlier archive checks, three lacked reported picks, eight fell outside the 1 to 40 Hz range and nine had a constant axis throughout the middle window. No substitute windows were chosen. The sample reflects available survey coverage, including a subset of Enfield."
)
sub("Matched ten-minute comparisons")
keys = ["audio_hz", "curve_hz", "maximum", "interior", "prominence"]
rows = [["Survey", "Sites", "Audio", "Plot", "Max", "Interior", "Prom."]]
for region, label in [
    ("enfield", "Enfield"),
    ("fallcreek", "Lower Fall Creek"),
    ("newfield", "Newfield"),
    ("salmon", "Salmon River"),
]:
    r = n["by_area"][region]
    rows.append([label, str(r["n"]), *[str(r[k]) for k in keys]])
for label, r in [("New York total", n), ("Jangany", m)]:
    rows.append([label, str(r["n"]), *[str(r["agree"][k]) for k in keys]])
table(rows, [177, 233, 291, 352, 425, 503])
small(
    "Table 1. Each entry counts matches within 20% of the reported peak. Audio and Plot are GPT-6.3 Astra predictions. Max selects the highest sample. Interior selects the tallest local peak away from the endpoints. Prom. selects the local peak that rises most above its surrounding baseline on the log H/V curve."
)
sub("Where the five-station lead came from")
para(
    "The plot reader and the prominence rule agreed on hit or miss at 109 of 122 New York stations. Astra alone matched nine and the rule alone matched four. The difference was +4.1 percentage points. A paired bootstrap resampling the four surveys 10,000 times gave a descriptive 95% interval from -8.8 to +13.3 points. With Lower Fall Creek removed, the difference was -2.8 points."
)
para(
    "The comparison with audio was more consistent. Omitting any one survey left a plot advantage of 64.8 to 80.0 points. Removing seven approximate Salmon River reference values left 99 matches from plots, 14 from audio and 94 from prominence among 115 remaining sites."
)
sub("Frequency error and recording length")
para(
    f"Median absolute error in New York was 0.061 octaves from plots, 0.076 from prominence and 2.147 from audio. One octave corresponds to a factor of two in frequency. At Jangany, separate audio tracks yielded {trk['axes_600']['within_20pct']} of 38 matches at ten minutes and {trk['axes_1200']['within_20pct']} at twenty. The numerical maximum rose from 30 to 33 matches as duration doubled."
)
small(
    "Surveys share local geology and processing conventions. Four groups give little precision. The intervals condition on the recorded predictions and exclude model variation, selection of methods and uncertainty in the reference picks."
)

page(4, "03    /    GROUNDWATER SALINITY", "Comparing two wells")
para(
    "Could Astra use airborne electrical sections to identify the less saline of two wells? Higher resistivity can suggest lower salinity, but clay and saturation complicate interpretation [8-10]."
)
sub("A blinded choice in both orders")
para(
    "Of 78 locations with reported total dissolved solids (TDS), 48 had a sounding within 300 m covering at least half the screened interval. Median separation was 110 m. Only three samples came from years after the 2016 survey. We excluded maps derived from test chemistry."
)
para(
    "Each image represented seven adjacent soundings in five depth bands. The black outline marked the target. We formed 24 disjoint pairs greedily by distance, requiring at least 500 m separation. We showed each pair in both orders. Astra transcribed all 96 centre readings correctly and selected the same site in each reversal."
)
table(
    [
        ["Method", "Pairs", "Correct", "Score"],
        ["Astra on two sections", "24", "16", "66.7%"],
        ["Higher centre resistivity", "24", "15.5", "64.6%"],
        ["Astra on shared test folds", "16", "10", "62.5%"],
        ["Numerical model on shared folds", "16", "9", "56.3%"],
    ],
    [314, 415, 503],
)
small(
    "Table 2. Reversed views count as one pair. Equal centre resistivity gets half credit. The last two rows restrict both methods to pairs whose two members were held out together. These rows overlap the first two."
)
para(
    "Astra gained 2.1 points over the centre rule (paired 95% bootstrap interval -4.2 to +8.3). The archived model scored 10 of 24 in each order and made eight consistent choices."
)
sub("Which wells should a team sample?")
para(
    "We also scored each image separately against a screening threshold of 2,000 mg/L TDS [11]. Among 43 wells in six areas with at least four candidates, just three met this threshold. We picked the highest-scoring quarter per area, rounded up. Astra alone found none in 14 picks. Terrain and screen depth selected two, as did the model adding electrical measurements, with or without Astra."
)
para(
    "For the numerical comparison we used 192 randomized trees per target, held out whole 5 km squares and removed training sites within 500 m or on a matching flight line. Adding Astra to the full model reduced mean absolute TDS error from 5,945 to 5,897 mg/L. The number of successful selections did not change."
)
small(
    "The threshold is a research screen. Irrigation also depends on crop, soil, drainage and chemistry."
)

page(5, "04    /    IMPLICATIONS AND SOURCES", "A testable role for the recorder")
para(
    "ALMA aims to support water security in the Middle East and North Africa. A practical next experiment is to compare a low-cost three-axis instrument with a reference instrument at the same sites. Retain the original timing and calibrations. Compare numerical and AI interpretations before looking at independent drilling and water quality results."
)
sub("Where a second reading might help")
para(
    "In an exploratory check after scoring, we flagged a reading when the larger of the plot and prominence estimates exceeded the smaller by more than 20%. This flagged 16 of 122 New York stations, including seven of 18 plot errors. Eleven errors remained among 106 unflagged stations. In Madagascar four flags caught two of five errors. This makes disagreement worth testing as a reason to request human review."
)
para(
    "Any field decision still needs geolocated surveys recorded before drilling, independent dry and productive outcomes, test flows and dated laboratory samples. We would advance discovery and salinity screening separately if a reliable benefit justified its cost. Neither comparison here reaches that standard."
)
tag("REPRODUCIBILITY")
para(
    f"All {calls} new responses reported gpt-6.3-astra. We used medium reasoning effort and separate requests without external tools. The earlier comparator was an archived Gemma 4 8B run. The protocol, code, prompt text, request hashes and measurements are available with this paper. The model calls cost approximately USD {cost:.2f} at standard rates [12], excluding acquisition and field costs. AI assisted with programming and drafting.",
    9.7,
    13.5,
    9,
)
small(
    "The study is retrospective. We knew the first survey results before the transfer check. Records were public and could have appeared in model training. We made no prospective test in MENA. Analysis by Project ALMA."
)
tag("DATA AND REFERENCES    /    OPEN EACH SOURCE")
refs = [
    (
        "A. Vergnano (2024). HVSR and TDEM geophysical surveys at Jangany, Madagascar. Zenodo.",
        "https://doi.org/10.5281/zenodo.12570786",
    ),
    (
        "Paschetto et al. (2025). Joint TDEM and HVSR interpretation on the Horombe plateau.",
        "https://doi.org/10.1016/j.jappgeo.2025.105872",
    ),
    (
        "USGS Office of Groundwater. Horizontal-to-vertical ambient-noise seismic method.",
        "https://water.usgs.gov/ogw/bgas/hvseismic/",
    ),
    (
        "USGS. Enfield Creek valley HVSR station records, New York. DOI 10.5066/P9ZFTDFY.",
        "https://doi.org/10.5066/P9ZFTDFY",
    ),
    (
        "USGS. Newfield HVSR station records, New York. DOI 10.5066/P9N6AZ4E.",
        "https://doi.org/10.5066/P9N6AZ4E",
    ),
    (
        "USGS. Lower Fall Creek HVSR station records, New York. DOI 10.5066/P13MDJSF.",
        "https://doi.org/10.5066/P13MDJSF",
    ),
    (
        "USGS. Salmon River HVSR station records, New York. DOI 10.5066/P946DA5G.",
        "https://doi.org/10.5066/P946DA5G",
    ),
    (
        "Ball and Davis (2020). Groundwater salinity data, Lost Hills and Belridge, California.",
        "https://doi.org/10.5066/P90SWJAV",
    ),
    (
        "Ball (2020). Inverted resistivity models from the 2016 San Joaquin Valley survey.",
        "https://doi.org/10.5066/F7G44PKR",
    ),
    (
        "Ball et al. (2020). Probabilistic salinity mapping with airborne electromagnetic data.",
        "https://doi.org/10.1029/2019WR026273",
    ),
    (
        "Ayers and Westcot. Water quality for agriculture. FAO Irrigation and Drainage Paper 29, Table 1.",
        "https://www.fao.org/4/T0234e/T0234E01.htm",
    ),
    (
        "OpenAI. Standard API pricing for GPT-6.3 Astra, checked December 2026.",
        "https://developers.openai.com/api/docs/pricing",
    ),
]
for i, (name, url) in enumerate(refs, 1):
    text(L, y + 9, str(i).zfill(2), 8.2, "Mono", gray)
    text(L + 23, y + 9, name, 8.9, "Body", blue)
    c.linkURL(url, (L + 21, H - y - 13, R, H - y + 2), relative=0)
    y += 15.5
print("page 5", round(y))
assert y < 784
c.save()
