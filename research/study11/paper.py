"""Build the Study 11 retrospective paper with the bundled Geist fonts."""
import json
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

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "results/groundwater/study11"
OUT = ROOT / "output/pdf/ALMA-Study-11.pdf"
OUT.parent.mkdir(exist_ok=True, parents=True)
A = "#2E3AE8"
K = "#171818"
S = "#50545A"
L = "#DADCE2"
W, H = A4
margin = 42
R = W - margin
width = W - 2*margin
web = "https://wassimply.github.io/project-alma/"
repo = "https://github.com/Wassimply/project-alma"
for name, weight in (("Body",400),("Medium",545),("Bold",655),("Mono",510)):
    stem = "GeistMono" if name == "Mono" else "Geist"
    f = Font(ROOT/"public/fonts"/(stem+"-Variable.woff2"), recalcTimestamp=False)
    f.flavor = None
    instantiateVariableFont(f, {"wght":weight}, inplace=True)
    for item in f["name"].names:
        if item.nameID in (1, 4, 6, 16):
            item.string = "ALMA" + name
    buf = BytesIO()
    f.save(buf)
    buf.seek(0)
    pdfmetrics.registerFont(TTFont(name, buf))

c = Canvas(str(OUT), pagesize=A4, invariant=True, pageCompression=1)
c.setTitle("Which groundwater survey sites were drilled in Ethiopia?")
c.setAuthor("Project ALMA")
c.setSubject("Ethiopia · GW4E drilling records, professional choices and electrical surveys")


def text(x,y,s,size=10,font="Body",color=K,right=False,url=None):
    span = pdfmetrics.stringWidth(s,font,size)
    x0 = x-span if right else x
    assert x0 >= margin-1 and x0+span <= R+1, s
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    c.drawString(x0,H-y,s)
    if url:
        c.linkURL(url,(x0,H-y-3,x0+span,H-y+size),relative=0)


def para(y,s,x=margin,w=width,size=11,leading=15.4,limit=76,color=S):
    style = ParagraphStyle("p", fontName="Body", fontSize=size, leading=leading, textColor=HexColor(color))
    p = Paragraph(s,style)
    _,height = p.wrap(w,H)
    assert height <= limit,(s,height,limit)
    p.drawOn(c,x,H-y-height)


def line(y,x=margin,end=R):
    c.setStrokeColor(HexColor(L))
    c.setLineWidth(.65)
    c.line(x,H-y,end,H-y)


def frame(n,tag):
    text(margin,44,"A L M A",15,"Bold",A,url=web)
    text(138,43,"OPEN WATER RESEARCH",8.6,"Mono",S)
    text(R,43,"STUDY 11    /    "+tag,8.6,"Mono",A,True)
    line(60)
    line(787)
    text(margin,810,"Project ALMA",9,"Medium",A,url=web)
    text(128,810,"Research library",9,"Medium",A,url=web+"publications.html")
    text(231,810,"Source code",9,"Medium",A,url=repo)
    text(R,810,"DEC 2026     /     0"+str(n)+" OF 06",8.3,"Mono",S,True)


data = json.loads((BASE/"benchmark.json").read_text())
strict = data["scenarios"]["documented_datum"]
grid = data["scenarios"]["assumed_grid"]
from .ethiopia import PLANS
m = margin
plans = {i:"https://gw4e.acaciadata.com/media/cluster0/"+p[0] for i,p in PLANS.items()}
assert data["observations"] == dict(pumping=12,dry_at_depth=1,early_stop=1)
assert strict["matched_bounds"]["electrical_minus_main"] == [-2,0]
assert strict["full_bounds"]["electrical_minus_main"] == [-3,1]
assert [s["sensitivity"]["50"]["either"] for s in (strict,grid)] == [7,9]


def section(y,title,body,limit=76):
    text(m,y,title,15.2,"Medium")
    para(y+11,body,limit=limit)


def header(n,tag,title,subtitle):
    frame(n,tag)
    text(m,109,title,26,"Medium")
    para(126,subtitle,size=12.4,leading=17.2,limit=58,color=K)


def table(y,xs,labels,records,step=27):
    line(y)
    for x,label in zip(xs,labels):
        text(x,y+17,label,8.5,"Mono",S)
    for j,row in enumerate(records):
        line(y+26+j*step)
        for k,(x,v) in enumerate(zip(xs,row)):
            text(x,y+26+j*step+step*.67,str(v),10.6,"Medium" if k==0 else "Body",A if k==0 else K)
    line(y+26+len(records)*step)


def block(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)


frame(1,"WORKING PAPER   /   ETHIOPIA")
text(m,108,"Which groundwater survey",33,"Medium")
text(m,147,"sites were drilled in Ethiopia?",33,"Medium")
text(m,181,"Project ALMA     /     31 December 2026     /     Retrospective study",10.2,"Mono",A)
para(211,"Can we trace a survey team’s recommendations through field marking and drilling? Ethiopia’s GW4E archive gives us a rare view of the decisions between an electrical survey and a working borehole.",size=14.1,leading=19.2,limit=80,color=K)
line(304)
text(m,331,"What crews recorded",16,"Medium")
text(R,331,"14 PRIMARY ATTEMPTS",9,"Mono",S,True)
for j,status in enumerate(["pumping"]*12+["dry_at_depth","early_stop"]):
    x = m + j*(width+4)/14
    block(x,353,(width+4)/14-4,56,{"pumping":A,"dry_at_depth":K,"early_stop":"#BBBFC8"}[status])
for x,n,kind,color in [(m,"12","Pumped water",A),(236,"1","Dry at 408 m",K),(397,"1","Stopped at 45 m",S)]:
    text(x,450,n,22,"Medium",color)
    text(x+33,449,kind,11.3,"Medium")
para(472,"Each square represents one primary attempt, grouped by outcome. Pumping establishes an encounter. Reliable yield and water quality require separate evidence.",size=10,leading=13.7,limit=44)
line(530)
section(560,"The link between plans and drilling","We reconstructed 17 local shortlists covering 50 proposed sites. Seven boreholes matched a recommendation within 50 metres on a documented datum. Two more matched under a common-grid assumption. The field annex changed two first choices.")
section(670,"An electrical benchmark with a clear limit","On three comparable shortlists, the main report’s first choice matched the drilled option three times, the field order twice and the lowest estimated resistivity once. Missing outcomes for alternatives leave the advantage in finding water unresolved.",limit=83)
c.showPage()

header(2,"METHODS","Two records of the same decision","The main report describes the technical recommendations. The marking annex records locations and access constraints in the field. We kept both versions.")
table(202,[m,243,326,407],["SOURCE","DOCUMENT","PDF PAGES","ROLE"],[
    ("Geophysical surveys","131","7–230","Layer interpretations"),
    ("Phase 2, chapter 6","53","58–90","Reference order"),
    ("Site marking, annex 14","139","4–26","Field order"),
    ("Drilling records","163–176","See p. 3","Actual work")],29)
section(383,"Reconstructing the choices","We restarted a shortlist whenever priority returned to one. Sixteen lists had three options and one had two. We paired rows by table, local sequence and sounding reference. The annex introduction mentions 51 sites, but we recovered 50 paired rows. We could not verify a further candidate.")
section(512,"Changes before drilling","The two orders differ on six rows. Eleven reference positions differ, seven by more than the local allowance in table 6.0 of the main report. In two lists the top option changes. The field records describe access constraints. Neither order establishes which signed instruction reached the crew.")
section(641,"Separating inputs and outcomes","Both planning documents date to 2020. Recorded drilling began in 2021–23. We saved the audit rules in local Git before reading the completion reports. The catalogue and two rank conflicts were already known. The electrical comparison and bounds are exploratory. We used no downhole logs to rank sites.",limit=94)
c.showPage()

header(3,"EVIDENCE","What counts as a water encounter?","A report needed a distinct drilled hole, a date and evidence of the depth crews reached. We reviewed GW4E records 163–176 and separated the primary borehole from any additional references.")
table(210,[m,220,281],["FIELD EVIDENCE","COUNT","INTERPRETATION"],[
    ("Water pumped",12,"Water present at the depth reached"),
    ("Dry through 408 m",1,"Explicit report of no water at final depth"),
    ("Work stopped at 45 m",1,"Outcome at the planned depth unknown")],32)
section(385,"Why a pumping test can fail even with water","Some crews obtained a positive discharge yet could not complete a reliable pumping test. We recorded an encounter in those cases. A proposed pumping rate, an intended use or a statement about construction alone would be insufficient.")
section(512,"Two additional mentions","One report describes an earlier productive borehole lost after construction. A second lists a separate 104 m hole. Its coordinates coincide with a third choice. Neither has a separate completion report in this collection. We kept both secondary references outside the 14 primary records.")
section(651,"A limit on interpretation","We preserved conflicts in the field records. Where summary and narrative depths differ, we checked the drilling account and distinguished the drilled and cased intervals. The public release contains grouped results. The source checks run locally on the original documents.",limit=91)
c.showPage()

header(4,"LOCATION CHECKS","Which matches survive a closer look?","We checked two recorded positions per primary attempt. A match needs one candidate in the same programme cluster and no competing position within 100 metres in either direction.")
table(202,[m,225,314,400,480],["RADIUS OR RULE","MAIN","FIELD","BOTH","EITHER"],[
    ("25 m",6,7,6,7),("50 m · primary",6,7,6,7),("100 m",6,7,6,7),
    ("Local, 10–100 m",6,7,6,7),("50 m · assumed grid",8,8,7,9)],26)
para(375,"Both means the same candidate in both versions. Either counts each primary attempt once. All seven primary links document WGS84. We used the programme’s UTM zone 37N where the zone was omitted. The local radii are an additional sensitivity check.",size=9.8,leading=13.7,limit=55)
section(466,"Two plausible links need confirmation","Locations in 165 and 169 coincide exactly with proposed points. Report 165 reproduces a WGS84 planning table on p. 9. Report 169 names the survey on p. 7. Neither specifies the datum for the completed hole. Assuming the common grid gives nine links at each radius. The dry hole then matches the main plan only.",limit=89)
section(592,"Five locations remain open","Reports 167, 175 and 176 give conflicting positions. Report 167 also says the first choice was drilled (p. 8). Reversing the axes in 168 gives an exact first-choice match, but the original coordinates stand pending verification. The nearest option in 163 is over 2 km away.",limit=84)
para(711,"The checks compare recorded coordinates. A copied survey position can agree perfectly even if the rig moved. Independent field records would help distinguish the two.",size=10.4,leading=14.2,limit=48,color=K)
c.showPage()

header(5,"BENCHMARK","How well did the rankings agree?","The benchmark counts when the first recommendation matched the option that crews drilled. The original ranking may itself have guided the crew.")
table(198,[m,244,300,362,427,496],["COMMON LISTS","LISTS","MAIN","FIELD","VES¹","DRAW²"],[
    ("One linked option",4,4,3,"–","1.33"),
    ("Including first start",5,4,3,"–","1.67"),
    ("Complete electrical data",3,3,2,1,"1.00"),
    ("Assumed grid, one linked",5,5,4,"–","1.67")],26)
para(340,"¹ Exploratory lowest modelled layer resistivity.  ² Expected number of matches under a uniform draw within each three-option list. These small, selected counts describe implementation. They provide no independent estimate of skill.",size=9.8,leading=13.5,limit=50)
text(m,425,"Three comparable shortlists",15,"Medium")
for j,(label,n) in enumerate([("Main report",3),("Field marking",2),("Lowest resistivity",1)]):
    y = 450+j*32
    text(m,y+11,label,10.7,"Medium")
    for slot in range(3):
        block(205+slot*92,y,87,13,A if slot<n else "#E9EBF4")
    text(R,y+11,str(n)+" of 3",10.4,"Mono",K,True)
para(557,"In the one list with two attempts, crews began the second option in November 2021 and the first in January 2022. The programme allowed two holes. One produced water and the other stopped at 45 m. They cannot establish a preference between a wet and a dry site.",limit=74)
section(666,"What the electrical rule reads","From report 131 we took a single modelled resistivity for the deepest interval identified as a likely aquifer, saturated or water bearing. We linked 25 of 50 candidates, covering five full lists. The minimum matched the main first choice twice. This is a different measurement from the Ghana fracture rule.",limit=90)
c.showPage()

header(6,"INTERPRETATION","How much can the evidence tell us?","On the three matched electrical lists, crews pumped water at each main first choice. The electrical rule selected one of those sites and two alternatives with unknown outcomes.")
section(222,"What the missing outcomes could change","Give each unobserved option either a water encounter or a miss. Count a shared choice equally for both methods. On the three lists, the electrical rule could tie the main report or encounter water at up to two fewer sites. On all five electrically complete lists the range widens to three fewer through one more.",limit=81)
para(328,"These logical bounds use only points matched in both plans, at the depths attained. They describe a fixed choice per list and carry no sampling confidence level or cost adjustment.",size=10.2,leading=14,limit=45)
section(410,"The next independent test","A new campaign should preserve the original electrical readings, geology, signed orders, location changes, drilling costs and every attempt. Freeze predictions before an independent custodian reveals outcomes. Compare encounters per equal budget, then test sustained flow and conductivity separately.",limit=85)
para(514,"The 14 primary records are now development evidence. No matched shortlist contains both a confirmed encounter and a confirmed dry alternative. Test failures in 166 and 170 also show why pumping alone cannot establish sustained supply.",size=10.4,leading=14.6,limit=60)
line(586)
text(m,612,"Sources and reproducibility",15,"Medium")
refs = [
    ("01","GW4E archive · Ethiopian groundwater exploration programme","https://gw4e.acaciadata.com/"),
    ("02","Phase 2, chapter 6 · priorities, local tolerances and depths",plans[53]+"#page=58"),
    ("03","Technical report 6 · geophysical surveys and layer tables",plans[131]+"#page=7"),
    ("04","Annex 14 · site marking and operational changes",plans[139]+"#page=4"),
    ("05","Audit protocol · recorded locally before report review",repo+"/blob/main/research/study11/ETHIOPIA_PROTOCOL.md"),
    ("06","Aggregate results, source checksums, code and Notebook 20",repo+"/tree/main/research/study11")]
for j,(n,label,url) in enumerate(refs):
    text(m,638+21*j,n,9.2,"Mono",S)
    text(m+31,638+21*j,label,10.3,"Medium",A,url=url)
text(m,769,"Project ALMA   /   Independent open research for water security in MENA and Africa",9.4,"Body",S)
c.showPage()
c.save()
(ROOT/"docs/study-11.pdf").write_bytes(OUT.read_bytes())
