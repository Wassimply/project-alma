"""Typeset the ALMA working paper from the saved, anonymous Study 09 exports."""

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
DATA = ROOT / "results/groundwater/study09"
PAPER = ROOT / "output/pdf/ALMA-Study-09.pdf"
PAPER.parent.mkdir(exist_ok=True, parents=True)


def load(k):
    return json.loads((DATA / f"{k}.json").read_text())


pilots = load("pilots")
checks = load("quality_checks")
quality = load("quality")
south = load("south_africa")
tz = load("tanzania")
mad = load("jangany")["methods"]
diagnostics = load("diagnostics")
mal = pilots["malawi"]["methods"]
elec = pilots["electrical"]["methods"]
hits = checks["oussja_missing"]["hits"]
assert [hits["deeper"][k] for k in ("lower", "upper")] == [12, 14]
assert tz["comparisons"]["within_100m_encounter"]["combined_minus_hits"]["terrain"] == [
    0,
    0,
]
assert [
    mal[x]["confirmed"] for x in ("external_astra", "local_astra", "external_logistic")
] == [2, 4, 6]
assert elec["product"]["confirmed"] == 21 and elec["astra"]["confirmed"] == 20
calls = sum(x["usage"]["calls"] for x in pilots.values())
cost = sum(x["usage"]["estimatedUSD"] for x in pilots.values())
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
c.setTitle("Choosing where to look for groundwater in MENA and Africa")
c.setAuthor("Project ALMA")
c.setSubject(
    "Working paper 09 • Groundwater prospectivity, electrical measurements and groundwater quality"
)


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
    text(R, 42, "09    /    " + label.upper(), 8.5, "Mono", gray, True)
    line(58)
    line(787)
    text(
        L,
        807,
        "PROJECT ALMA    /    WORKING PAPER    /    30 DEC 2026",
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


head(1, "Overview")
text(L, 114, "Choosing where to look", 34, "Head")
text(L, 155, "for groundwater in MENA", 34, "Head")
text(L, 196, "and Africa", 34, "Head")
text(
    L,
    229,
    "Regional maps, electrical surveys and multimodal AI across seven countries",
    12,
    "Body",
    gray,
)
line(250)
y = section(284, "Abstract")
y = para(
    y,
    "Can a survey team identify more promising sites with the same budget? We examined public records from Côte d’Ivoire, Iraq, Madagascar, Malawi, South Africa, Tanzania and Tunisia. The study separated water encounters, logged flow, field judgments and salinity. Each supports a different decision.",
)
y = para(
    y + 12,
    "<b>The most actionable lead concerns existing wells.</b> In northeast Tunisia, choosing the 16 deepest of 63 candidates yielded 12 confirmed passes on a conductivity screen, two failures and two unmeasured outcomes. A model trained in Iraq could at best tie that rule. Other surveys did not establish a transferable gain.",
)
y = para(
    y + 12,
    "<b>The most promising sensor result concerns subsurface structure.</b> At 35 sites in Madagascar, a hybrid reduced average error in predicting an electrical resistivity estimate by 7.58% relative to a training median. The gain varied by survey line. These sites lacked independent drilling outcomes.",
)
y = para(
    y + 12,
    "In Tanzania, adding electrical profiles to terrain selected no additional documented water encounters. None of the datasets supported the full combination of satellite, electrical, vibration and drilling evidence across enough independent campaigns. All analyses are exploratory.",
)
line(635)
text(L, 665, "Decision", 14, "Head", blue)
para(
    683,
    "Retain the inexpensive reference rules and test them on new surveys. No method met the joint reliability and cost requirements for a field trial. A future gain in water encounters alone could qualify for blind validation alongside planned drilling.",
    11.5,
)
end()

head(2, "Design")
title("What counts as a discovery?")
y = para(
    137,
    "A team with a fixed number of inspections needs to know how many successful sites it can select. We used a shortlist of one quarter of available candidates per eligible group, rounded up. We kept the decision distinct from the measurement used to inform it.",
)
y = table(
    214,
    ["QUESTION", "EVIDENCE NEEDED", "GAP IN THESE DATA"],
    [
        ("Water encounter", "Strike by planned depth", "Plans often absent"),
        ("Productivity", "Comparable pumping test", "Duration varies"),
        ("Salinity screen", "Measured chemistry", "Some readings missing"),
        ("Ground structure", "Independent instrument", "Limited site overlap"),
    ],
    [L + 8, L + 308, R - 8],
    32,
)
y = section(y + 39, "Two independent experiments")
y = para(
    y,
    "<b>09A · Regional evidence.</b> We compared maps and Earth observation with simple rules on historical drilling and construction records. A separate quality test ranked existing wells for sampling. When possible, we tested the same sites with and without five earlier local outcomes.",
)
y = para(
    y + 11,
    "<b>09B · Matched instruments.</b> A full comparison needs electrical and seismic measurements at the same locations, recorded before a documented drilling decision. Tanzania supports an electrical comparison. Madagascar links the two instruments. Neither supplies the full experiment.",
)
y = section(y + 35, "How to read the results")
y = para(
    y,
    "All shortlists concern locations someone already selected for drilling or sampling. We report confirmed hits and unresolved records. Missing outcomes take the same value under both methods. Where ties are averaged, fractional counts represent the expected number of hits. Ranges over missing outcomes are separate from statistical uncertainty.",
)
para(
    y + 11,
    "The pilots use different endpoints and eligibility rules. We report them separately. The evidence comes from historical public archives, some of which informed the study design. ALMA has no independent prospective validation here.",
    10.5,
    color=gray,
)
end()

head(3, "Water quality")
title("The clearest lead came from Tunisia")
y = para(
    137,
    "In the Oussja plain, 63 existing wells had both depth and elevation. Of those, 21 met the field conductivity screen of 3,000 µS/cm or less, 34 exceeded it and eight lacked a reading. We restored those eight in a follow-up to the original complete-record analysis.",
)
text(L, 224, "Possible passes among 16 wells selected", 14, "Head")
text(
    L,
    246,
    "Known successes in blue. Pale extensions show the effect of missing readings.",
    9.5,
    "Body",
    gray,
)
for i, (label, k) in enumerate(
    [
        ("Deepest first", "deeper"),
        ("Highest site first", "higher"),
        ("Depth percentile model", "relative_depth"),
        ("Depth in metres model", "raw_depth"),
        ("Uniform selection", "uniform"),
    ]
):
    a, b = hits[k]["lower"], hits[k]["upper"]
    y = 274 + 30 * i
    text(L, y + 4, label, 10.3)
    x = L + 161
    scale = 14.7
    rect(x, y - 6, 16 * scale, 11, light)
    rect(x, y - 6, b * scale, 11, "#B8BCFA")
    rect(x, y - 6, a * scale, 11, blue)
    text(
        R,
        y + 4,
        (
            f"{a:.0f}–{b:.0f}"
            if a.is_integer() and b.is_integer()
            else f"{a:.2f}–{b:.2f}"
        ),
        10.2,
        "Mono",
        right=True,
    )
y = para(
    424,
    "The model trained on 124 Iraqi wells. For 53 of the 55 complete Tunisian examples, depth lay outside its 40–130 m training range. Replacing metres with relative depth in each inventory helped. The model still tied or trailed deepest-first selection by one pass under every assignment of missing readings.",
)
y = para(
    y + 12,
    "Depth and elevation correlated strongly in the 55 complete records (Spearman 0.905). The data cannot isolate their effects. All 16 Erbil wells passed, leaving no discrimination test. In a separate check on eight Mosul wells, the percentile model found one pass in two selections in each of four seasons.",
)
y = section(y + 35, "Dissolved solids gave a different answer")
y = para(
    y,
    "Across three other Tunisian surveys, 13 of 82 complete records met the reported dissolved solids screen of 2,000 mg/L or less. Relative depth picked four in 22 selections. Shallowest first picked five. A random draw averaged 3.49. The distinction between reported and independently measured chemistry matters here.",
)
para(
    y + 10,
    "These screening outcomes cannot establish drinking safety, crop suitability, water availability or sustainable supply. The surveys differ in date and setting.",
    10.1,
    color=gray,
)
end()

head(4, "Site selection")
title("When local records helped")
y = para(
    137,
    "The Malawi archive has 152 records. Its fields for strikes, discharge and water chemistry are empty. We used the crews’ assessment of suitability for further use as a separate outcome. Of 30 later southern sites, 15 were marked suitable.",
)
y = para(
    y + 10,
    "We trained on 27 earlier sites in other areas. The calibrated run added five earlier southern records. Inputs included terrain, seasonal Sentinel-2 vegetation and moisture indices and rainfall before the decision year. Astra saw anonymized summaries and index charts. Its initial run had no labeled examples. The trained models had development labels.",
)
y = table(
    290,
    ["METHOD", "NO LOCAL RECORDS", "FIVE LOCAL RECORDS"],
    [
        (
            label,
            f"{mal['external_' + k]['confirmed']} / 8",
            f"{mal['local_' + k]['confirmed']} / 8",
        )
        for label, k in [
            ("Logistic regression", "logistic"),
            ("Extra Trees", "all"),
            ("GPT-6.3 Astra", "astra"),
            ("Trees and Astra", "hybrid"),
        ]
    ],
    [L + 8, L + 300, R - 8],
    28,
)
y = para(
    y + 16,
    "The local examples moved Astra from two to four hits. Ties allow 2–4 and 3–5 hits, respectively. The improvement came in 2024 alone. Uniform draws with the same annual quotas yielded 3.94 expected hits. They reached six or more in 9.5% of draws by exact calculation, before accounting for the many methods tested.",
)
y = para(
    y + 10,
    "With the test direction reversed in a later diagnostic, logistic regression selected five suitable sites in six picks, versus 5.22 expected uniformly. Twenty of 23 candidates were already suitable. Neither comparison validates a gain in discovering water.",
)
y = section(y + 32, "South Africa and Tanzania")
y = para(
    y,
    "In indexed South African tables, a terrain model selected six positive airlift outcomes in eight picks, versus five for relative elevation. Uniform selection would reach six or more about 51% of the time. Seven of 27 eligible attempts had unresolved strike status. Three reported locations fell outside the town checks.",
)
para(
    y + 10,
    "In Tanzania, 16 of 30 boreholes matched earlier electrical soundings. Nine had evidence of water, three were explicitly dry and four were unresolved. Adding electrical data to terrain gave zero extra expected hits in three selections. All dry cases were in one region.",
    10.6,
)
end()

head(5, "Geophysics")
title("Reading two instruments together")
y = para(
    137,
    "At Jangany, Madagascar, 35 seismic records matched electrical profiles. We predicted log resistivity over 10–40 m from ground motion. Each fit learned from four survey lines and predicted the fifth. The reference used the median of the four training lines.",
)
y = table(
    212,
    ["PREDICTOR", "MEAN ERROR", "CHANGE", "LINES BETTER"],
    [
        (
            name,
            f"{mad[k]['mae_log']:.4f}",
            f"{mad[k]['change_vs_median_pct']:+.2f}%"
            if k != "training_median"
            else "—",
            str(mad[k]["lines_improved"]) + " / 5" if k != "training_median" else "—",
        )
        for name, k in [
            ("Training median", "training_median"),
            ("Full curve · 250 seconds", "curve_250"),
            ("Full curve · 600 seconds", "curve_600"),
            ("Full curve · 1,200 seconds", "curve_1200"),
            ("Astra peak · audio", "astra_audio_600"),
            ("Astra peak · plot", "astra_plot_600"),
            ("Plot and curve hybrid", "hybrid_600"),
        ]
    ],
    [L + 8, L + 275, L + 370, R - 8],
    26,
)
y = para(
    y + 12,
    "Mean absolute error uses natural log resistivity. Negative change indicates less error. The preselected 600-second curve gave a 1.74% reduction. The 7.58% hybrid result was a secondary comparison. Leaving one line out of the analysis reversed its advantage in one check.",
    10.6,
)
y = para(
    y + 10,
    "The plots compare horizontal and vertical motion by frequency. We reused verified Study 08 peak estimates from plots and accelerated audio. Regression linked these estimates to electrical profiles. No independent outcome in this survey established groundwater presence, flow or salinity.",
    10.6,
)
y = section(y + 33, "A simpler rule matched the hybrid in Côte d’Ivoire")
y = para(
    y,
    "In 82 schist sites from the previously studied Bagoué archive, 61 reported flow above 1 m³/h. The electrical width × magnitude rule, logistic regression, Extra Trees and hybrid each selected 21 of 21 above this threshold. Astra alone selected 20. A different tie order could yield 19–21.",
    10.6,
)
para(
    y + 10,
    "The models used 272 records from other rock classes. Astra saw only the two electrical measurements. Masked locations and uncertain interpretation dates preclude an independent geographic or predrilling claim.",
    10.2,
    color=gray,
)
end()

head(6, "Evidence and sources")
title("What would justify a field trial?")
y = para(
    137,
    "The unit of independent evidence is a survey campaign. Linked drilling attempts, nearby sites, repeated sampling rounds and lines within a single survey cannot be counted as independent campaigns. No primary comparison had enough independent campaigns with the required outcomes.",
)
y = para(
    y + 11,
    "The proposed test counts a win only if missing results cannot erase the gain. With eight comparisons, even eight wins in eight surveys merely clear the mathematical minimum under the one-sided sign test. At an assumed 80% win rate, the first sample size reaching 80% power is 31 independent surveys. This is a design scenario.",
)
y = section(y + 31, "Cost and reproducibility")
y = para(
    y,
    f"We completed {calls} new GPT-6.3 Astra requests with estimated usage of US${cost:.2f}. Three repeated electrical inputs reused earlier responses in the same batch. In Malawi, we compared 30 paired predictions with and without examples. We made no new audio calls.",
)
y = para(
    y + 10,
    "Field prices were unavailable. We calculated break-even spending and sensitivity to incremental screening costs in units of one follow-up visit. A model selecting the same number of successes as a simpler rule cannot justify any additional expense on that endpoint. No field savings have been demonstrated.",
)
y = para(
    y + 10,
    "The next independent test should compare the inexpensive depth and elevation rules with the percentile model across coastal basins. Freeze predictions before sampling. A separate drilling study needs planned depths, verified dry holes, pump tests and sensor links made before drilling.",
)
line(552)
text(L, 581, "Selected sources and reproduction files", 14, "Head")
links = [
    ("01    Malawi · openwashdata", "https://doi.org/10.5281/zenodo.17543305"),
    (
        "02    Tanzania · JICA survey",
        "https://openjicareport.jica.go.jp/pdf/11873395_03.pdf",
    ),
    (
        "03    South Africa · DWS reports",
        "https://www.dws.gov.za/ghreport/reports/2.2%282747%29.pdf",
    ),
    ("04    Côte d’Ivoire · Bagoué", "https://zenodo.org/records/5571534"),
    ("05    Madagascar · Jangany", "https://zenodo.org/records/12570786"),
    (
        "06    Iraq · Maysan chemistry",
        "https://data.mendeley.com/datasets/rg23vtdw8s/1",
    ),
    (
        "07    Tunisia · Oussja study",
        "https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2016/Ben%20Ammar%20et%20al%20EnvEarthSc%202016.pdf",
    ),
    ("08    FAO · irrigation salinity", "https://www.fao.org/4/T0234e/T0234E01.htm"),
    ("09    CHIRPS · rainfall", "https://www.chc.ucsb.edu/data/chirps"),
    ("10    OpenAI · API pricing", "https://developers.openai.com/api/docs/pricing"),
]
for i, (label, url) in enumerate(links):
    link(L + 251 * (i % 2), 610 + 20 * (i // 2), label, url)
para(
    714,
    "The accompanying study folder contains the analysis specification, detailed source credits, archived results and checks. Notebooks 13–18 reproduce the evidence without API access. The study uses derived Copernicus Sentinel data from 2019 and Mapzen terrain tiles.",
    9.65,
    color=gray,
)
end()
c.save()
print(PAPER)
