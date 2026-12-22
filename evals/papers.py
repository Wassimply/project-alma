"""Build the technical report and proposed field protocol. Run from the repository root with reportlab 4."""
from pathlib import Path
import json, math, statistics, struct, wave
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from mark import mark

OUT=Path('output/pdf')
OUT.mkdir(parents=True,exist_ok=True)
W,H=A4
INK='#171818'
GRAY='#666868'
BLUE='#2E3AE8'
LEFT=49
WIDTH=W-2*LEFT
def txt(x,y,body,size=10,face='Helvetica',color=INK):
    c.setFillColor(HexColor(color))
    c.setFont(face,size)
    c.drawString(x,H-y,body)
def rule(y):
    c.setStrokeColor(HexColor('#DADADA'))
    c.setLineWidth(.6)
    c.line(LEFT,H-y,W-LEFT,H-y)
def start(key,title,series,count):
    global c, num, paper, total
    c=Canvas(str(OUT/f'ALMA-{key}.pdf'),pagesize=A4,invariant=1)
    c.setAuthor('Project ALMA')
    c.setTitle(title)
    paper=series
    num=0
    total=count
def page(label,title,sub):
    global y,num
    if num:
        assert y<784,(paper,num,y)
        c.showPage()
    num+=1
    mark(c,LEFT,H-49,17)
    txt(LEFT+23,46,'ALMA',13,'Helvetica-Bold')
    txt(139,45,'RESEARCH   /   '+paper,9,'Courier',GRAY)
    txt(435,45,'DEC 2026   /   v0.2',9,'Courier',GRAY)
    rule(62)
    txt(LEFT,91,label.upper(),10,'Courier',BLUE)
    y=104
    para(title,26,29,11,'Helvetica-Bold')
    para(sub,12.5,16.5,14,'Helvetica',GRAY)
    rule(y)
    y+=16
    rule(789)
    txt(LEFT,809,'Project ALMA    /    Working draft    /    Not peer reviewed',9,'Helvetica',GRAY)
    txt(505,809,f'{num:02} / {total:02}',9,'Courier',GRAY)
def para(s,sz=11,leading=14.7,gap=9,font='Helvetica',color=INK):
    global y
    style=ParagraphStyle('text',fontName=font,fontSize=sz,leading=leading,textColor=HexColor(color),spaceBefore=0,spaceAfter=0)
    p=Paragraph(s,style)
    _,ph=p.wrap(WIDTH,1000)
    p.drawOn(c,LEFT,H-y-ph)
    y+=ph+gap
def head(t):
    global y
    y+=5
    para(t,14,17,5,'Helvetica-Bold')
def note(t):
    para(t,9.5,12.5,9,'Helvetica',GRAY)
def table(rows,positions):
    global y
    for i,row in enumerate(rows):
        if i==0:
            c.setFillColor(HexColor('#F6F6F6'))
            c.rect(LEFT,H-y-25,WIDTH,25,fill=1,stroke=0)
        for j,s in enumerate(row):
            txt(LEFT+positions[j]+6,y+16,s,9.5,'Helvetica-Bold' if not i else 'Helvetica')
        y+=25
        rule(y)
    y+=10
def ref(i,label,url):
    para(f'<a color="{BLUE}" href="{url}">[{i}] {label}</a>',9.7,12.8,6)
def end():
    print(paper,num,'last line',round(y))
    assert y<784 and num==total
    c.save()
def wavepanel():
    global y
    for i in (1,2,3):
        with wave.open(f'evals/media/s{i}.wav','rb') as f:
            x=struct.unpack('<64000h',f.readframes(64000))
        delta=[b-a for a,b in zip(x,x[1:])]
        rms=[math.sqrt(sum(v*v for v in delta[j:j+320])/320) for j in range(0,len(delta)-319,320)]
        ratio=[v/statistics.median(rms) for v in rms]
        txt(LEFT,y+27,'S'+str(i),10,'Courier')
        txt(LEFT+449,y+27,f'{max(ratio):.2f}x',10,'Courier')
        c.setStrokeColor(HexColor(BLUE))
        c.setLineWidth(.95)
        path=c.beginPath()
        for j,v in enumerate(ratio):
            (path.moveTo if not j else path.lineTo)(LEFT+36+2.02*j,H-y-34+3.2*v)
        c.drawPath(path)
        y+=37
    y+=6

scores=json.loads(Path('results/baseline/scores.json').read_text())
assert [r['id'] for r in scores['rows'] if not r['passed']]==['J13'], 'Review paper conclusions after any results change'
start('evaluation','Testing irrigation reasoning across records, charts and sound','WORKING PAPER 01',5)
page('01   /   Technical report','Testing irrigation reasoning across records, charts and sound','A multimodal language model evaluation using a simulated farm in Tunisia and industrial pump recordings')
head('Abstract')
para('Would a model distinguish a change in irrigation rate from a change in runtime? Would it reject a choice between two normal sounds? We constructed 13 synthetic cases around a 12-hectare farm. A single structured response per case matched the reference on all eight farm records, both chart readings and two of three audio comparisons. When neither recording contained the target bursts, the model chose the second clip. On a separate industrial pump check, the model selected the abnormal recording in four of eight presentations and flagged two of four normal pairs. No task measures avoided irrigation.')
head('1   /   Research question')
para('Water use increased from a five-day mean of 515.4 to 720 m³/day. Runtime remained at six hours while line pressure fell from 3.18 to 2.10 bar. An increase in delivered volume per operating hour is consistent with several mechanisms, including a changed valve configuration, a leak or a meter error. The record does not identify a unique mechanism.')
para('We test calculation, sensitivity to changed evidence and the ability to withhold an unsupported claim. Following behavioral testing [1], we alter a small number of inputs and specify the required output changes. The tests assess separate modalities. They do not measure the benefit of fusing them.')
head('Table 1   /   Complete case agreement')
table([['Input','Cases','Passed','What changed'],['Records','8','8','Exposure, labels, inputs or missingness'],['Charts','2','2','Position of the wettest zone'],['Audio pairs','3','2','Order and presence of injected bursts']],[0,105,177,245])
note('A case passed only if every field matched. Cases share inputs and have unequal task difficulty. A pooled success rate would conceal the negative control failure.')
head('Scope')
para('These are designed checks of model behavior under explicit instructions. The data contain no harvest, independent field inspection, measured treatment effect or confirmed mechanical fault. A prospective trial is specified separately in Protocol 02.')
page('02   /   Methods','A record is a set of testable claims','The inference runner receives measurements and instructions. Labels and scores remain in a separate process.')
head('2.1   /   Hydraulic and crop calculations')
para('Let V be daily metered volume and h pump hours. We compare the last day with the first five. The reference flow is the sum of the first five volumes divided by the sum of their operating hours. Relative volume change is 100 × (V_last / mean V_base - 1). A zero denominator requires abstention. Directions use a ±5% stability band, with missing pressure classified as unknown.')
para('The supplied crop coefficient and reference evapotranspiration give standard ETc = 1.10 × 5.8 = 6.38 mm/day [2]. This equals 765.6 m³/day on 12 ha. At nominal 90% application efficiency, a replacement-only calculation gives 850.7 m³/day. Effective rain, storage, stress and actual efficiency remain unknown. The 12 mm forecast at 75% probability is not credited as received rainfall.')
head('2.2   /   Spatial evidence')
table([['Zone','Water (m³)','VWC (%)','NDVI change','NDMI','Rule output'],['A','160','29','-0.01','0.39','Neither'],['B','160','17','-0.25','0.08','Possible stress'],['C','240','39','-0.02','0.51','Above capacity'],['D','160','19','-0.17','0.12','Possible stress']],[0,48,134,203,301,365])
para('Volumetric water content (VWC) above 32% sets an excess flag. A decline in normalized difference vegetation index (NDVI) of at least 0.10 together with VWC at or below 23% sets a stress flag. The latter threshold is the midpoint of 14% wilting point and 32% field capacity. These are exercise labels. They do not diagnose crop stress or define irrigation thresholds.')
para('The normalized difference moisture index (NDMI) supplies context. We lack acquisition dates and cloud quality data. The chart task instead displays numeric moisture values over four bars. Reassigning values to labels tests visual extraction and position dependence.')
head('2.3   /   Signed differences')
para('For a 0.5 m uniform root zone, total available water would be 90 mm [2]. The raw signed difference in C is (0.32 - 0.39) × 500 = -35 mm. Physical depletion is bounded below at zero. A single high point reading cannot determine drainage.')
page('03   /   Findings','A control pair changes the interpretation','The model located the bursts in both orders. It also selected a clip when the event was absent.')
head('3.1   /   Perturbations of the record')
para('The model returned a 39.7% rise in daily water for J01 and J02. At 8.4 hours in J02, the final rate was 85.7 m³/h, close to the 85.9 m³/h baseline. The model changed its flow classification from up to stable. It withheld pressure direction in J03, reassigned zone flags in J04 and updated ET to 3.99 mm/day in J05. It handled the near-baseline and reversed endpoints in J06 and J07. With no baseline pumping in J08, it returned null for change and unknown for flow direction.')
head('3.2   /   Acoustic specificity')
para('Each four-second, 16 kHz mono signal combines 110 and 330 Hz tones with additive noise. S2 adds six decaying 1,650 Hz bursts to S1. S3 varies only the random noise seed relative to S1. The model receives the clips inline in the order shown, with no filenames or labels.')
table([['Case','Clip A','Clip B','Expected','Model','Fault confirmed'],['J11','S1','S2','B','B','No'],['J12','S2','S1','A','A','No'],['J13','S1','S3','Neither','B','No']],[0,62,126,187,275,344])
head('Figure 1   /   Energy of the first difference')
wavepanel()
note('Each trace shows consecutive complete 20 ms windows from 0 to 3.98 seconds. Values at right give peak RMS divided by median RMS. Shared vertical scale. Raw audio is in evals/media.')
para('A post-hoc detector using a peak-to-median threshold of 3 separates these clips. We chose this contrast after seeing the failure. Its apparent advantage cannot establish superiority. J13 supplies one negative pair, insufficient to estimate a false-positive rate for deployment.')
page('04   /   Reproducibility','What this test leaves unresolved','A score can change because the input, the instructions, the output format or the reader changed.')
head('4.1   /   Execution and scoring')
para('The Responses API received one fresh request per case, model gpt-6.3-astra, low reasoning effort, strict structured output and a 1,200-token output limit. The reference labels were prepared separately from the inference runner. We retain the returned model ID, creation time, token counts, request digest and extracted answer. The model alias and stochastic generation limit exact replication.')
para('Every required field must match. Zone sets ignore order. Direction, booleans, nulls and chart integers require exact agreement. Absolute tolerances are 0.1 m³ for mean daily volume, 0.1 percentage points for change and 0.01 mm/day for ET. The scoring implementation followed inference. The tolerances were not preregistered. The notebook reports a rounding sensitivity check.')
head('4.2   /   Threats to validity')
para('Shared source measurements, one response per input and reversed pairs preclude treating the 13 tests as independent trial units. We report counts without population confidence intervals. Some controls modify the endpoint alone and are not complete agronomic trajectories. Explicit rules scaffold the record tasks. A deterministic calculator should remain the reference for these quantities.')
para('The separate ALMA AI narrative used medium reasoning effort and different instructions. Its evidence checks are qualitative. The structured results cannot certify its open-ended advice. Another concern is domain shift. Industrial sounds such as MIMII [3] can test equipment discrimination but cannot establish reliability on agricultural phones.')
head('4.3   /   Next falsification test')
para('Freeze the model version, prompt, scoring and comparator before collection. Split by farm and machine before segmentation. Collect consented normal operations and verified faults across loads, phone models and ambient noise. Include normal-normal pairs. Report false alerts per operating hour and sensitivity at a prespecified alert budget, with uncertainty clustered by farm.')
head('References and replication')
ref(1,'Ribeiro et al. (2020). Beyond Accuracy. ACL. doi:10.18653/v1/2020.acl-main.442','https://aclanthology.org/2020.acl-main.442/')
ref(2,'Allen et al. (1998). Crop evapotranspiration. FAO Irrigation and Drainage Paper 56, chapters 6 and 8.','https://www.fao.org/4/X0490E/x0490e00.htm')
ref(3,'Purohit et al. (2019). MIMII Dataset. DCASE. Audio corpus and documentation.','https://zenodo.org/records/3384388')
ref(4,'Project ALMA. Cases, scoring code, cached responses and notebook.','https://github.com/Wassimply/project-alma')
real=json.loads(Path('results/pumps/baseline/scores.json').read_text())
assert [real[k] for k in ['paired_correct','both_orders_correct','controls_correct','control_false_alarms','uncertain']]==[4,1,2,2,0]
page('05   /   External audio check','Order sensitivity on real pump audio','Sixteen recordings, four pump IDs and twelve comparisons.')
head('5.1   /   Selection and masking')
para('The public MIMII +6 dB pump archive [3] contains four pump IDs. Before auditioning, we selected normal indices 0, 1 and 2 and abnormal index 0 for each ID. We extracted the first channel at the original 16 kHz, 16-bit resolution for all ten seconds. Hitachi mixed recorded equipment sounds with industrial background noise.')
para('We sent only the ordered waveform pair and a common prompt. The same model received neither filenames nor source labels. Separate calls used low reasoning effort, a 650-token limit and four options (A, B, neither or uncertain). We counted exact matches, reporting uncertainty separately. Each mixed pair appeared in both orders. The other two normal clips formed a control pair.')
head('Table 2   /   Raw selections by presentation order')
table([['Pump','Normal then abnormal','Abnormal then normal','Two normal'],['Expected','B','A','Neither'],['00','B','A','Neither'],['02','A','B','Neither'],['04','B','B','B'],['06','B','B','B']],[0,78,232,377])
head('5.2   /   Results and implications')
para('The model selected the abnormal clip in 4/8 presentations. Always choosing B would also score 4/8. Only ID 00 was correct in both orders. On ID 02 the model consistently chose the normal clip. For IDs 04 and 06, the selection remained B after reversal. Two of four normal-only pairs prompted a false alert. There were no uncertain responses.')
para('These four mixed pairs are a convenience sample, not eight independent examples. Variation across repeated model calls could also explain order sensitivity. There is no basis for an estimate of farm performance, a diagnosis of leakage or an irrigation decision. Replication needs more machines, independent sessions and a fixed false-alert budget.')
note('Source: Hitachi Ltd., Purohit et al. (2019), MIMII, doi:10.5281/zenodo.3384388. Channel-one adaptations retain CC BY-SA 4.0. Source paths and checksums are in evals/mimii/manifest.json.')
ref(5,'Replication notebook, waveforms and full acoustic decisions','https://github.com/Wassimply/project-alma/blob/main/notebooks/02_pumps.ipynb')
end()
start('trial','Measuring irrigation savings while preserving tomato yield','PROTOCOL 02',3)
page('01   /   Proposed field protocol','Measuring irrigation savings while preserving tomato yield','A matched, cluster-randomized trial proposal for grower review in northern Tunisia. No farms have been enrolled under this protocol.')
head('1   /   Objective and decision rule')
para('Can human-reviewed ALMA alerts reduce seasonal irrigation applied per planted hectare without an unacceptable decline in marketable tomato yield? The target population is volunteer farms growing irrigated tomatoes with calibrated meters, comparable planting dates and reliable harvest records. The target contrast is the average effect of offering the service for one season among enrolled units.')
para('Let W be total seasonal metered irrigation in m³ divided by planted hectares and Y be graded marketable kilograms divided by the same area. Let C denote ordinary practice and A denote the offer of ALMA alerts. Define water benefit as W(C) - W(A), and yield effect as Y(A) - Y(C). For each endpoint, average the within-pair differences with equal weight per independent pair.')
head('Two conditions for a positive finding')
table([['Endpoint','Required lower confidence bound','Interpretation'],['Water benefit','Greater than 0 m³/ha','Less irrigation applied'],['Yield effect','Greater than -M kg/ha','Yield loss within margin']],[0,118,316])
para('Both one-sided 97.5% lower bounds must clear their thresholds. This intersection-union decision rejects a joint null if both individual nulls are rejected. Failure to clear the yield margin is inconclusive for preservation even when a test for a yield difference is nonsignificant. Report both estimates and two-sided 95% intervals regardless of the decision.')
para('Growers and an independent agronomist must set M before randomization using cultivar, grade requirements, economic loss tolerance and historical variability. A tolerated loss cannot be described as identical yield. Report the observed yield difference and the chosen margin together [1].')
head('Scope of the water claim')
para('The estimand is applied irrigation. Reuse, drainage and changes in planting decisions can alter basin effects [2]. Report withdrawals by source and any expansion of irrigated area separately. A regional conservation claim would require accounting for changes in consumptive use, return flows and hydrological boundaries.')
page('02   /   Design and safeguards','Randomize independent irrigation units','Separate the effect of receiving advice from differences in observation intensity, weather and grower practice.')
head('2.1   /   Eligibility and allocation')
para('Map water sources, manifolds and decision makers before matching. When plots share pressure, a grower who can transfer the advice, or a binding water allocation, combine them into one assignment unit. Exclude sites without a viable comparison unit or a trustworthy meter. Do not count repeated sensor readings as independent experimental units.')
para('Match farms or independent blocks on planting window, cultivar, soil texture, irrigation system, area and historical water use. Freeze the pair list and identifiers. An independent coordinator generates one fair random assignment per pair with an archived seed, concealed until allocation. Document unmatched units and reasons for exclusion. Pair matching follows the design logic of Imai et al. [3].')
head('2.2   /   Intervention and comparison')
para('Both groups receive the same calibrated instruments, scheduled measurement visits and emergency safety reporting. Comparison growers retain their ordinary decision process. Intervention growers also receive a short evidence summary in a preferred language, a proposed verification and a record of uncertainty. Operators retain authority. The system cannot actuate pumps, valves or robots.')
para('Freeze the prompt, model identifier, feature definitions, missing-data policy and delivery schedule before the season. Archive each alert, its supporting measurements, whether the grower saw it, the result of inspection and the action taken. Record outages, overrides and model changes. Do not silently substitute another model.')
head('2.3   /   Ground truth and consent')
para('At planting and harvest, reconcile each meter with an independent measurement. Log rain, pressure and timing. Use moisture probes at several positions and depths. Align timestamped satellite observations with field visits and record cloud masks. Record the preselected marketability definition, weigh graded yield and blind graders to assignment wherever possible.')
para('Obtain local review and informed permission for participation and each media type. Offer a non-recorded path. Withhold precise coordinates, faces and voices from public releases. Specify access, deletion, withdrawal and retention terms before collection. A suspected unsafe recommendation suspends advisory delivery pending independent review.')
page('03   /   Statistical analysis plan','Plan around pairs, not sensor readings','The examples below illustrate design sensitivity. They do not prescribe a recruitment target or forecast savings.')
head('3.1   /   Planning sensitivity')
para('For one endpoint with true distance D above its null boundary and paired standard deviation S, a normal approximation gives n = ceil(((1.96 + 1.282) × S / D)²) complete pairs for 90% marginal power. For water, D is the expected benefit. For yield, D equals M plus the expected yield effect. The table rounds required recruited pairs up again after allowing for 15% pair loss.')
table([['D / S','Complete pairs','Pairs to recruit','Independent units']]+[[f'{d:.2f}',str(n),str(math.ceil(n/.85)),str(2*math.ceil(n/.85))] for d in (.3,.5,.8) for n in [math.ceil((3.242/d)**2)]],[0,83,206,344])
para('Use the larger endpoint requirement. If both marginal powers reach 90%, the union bound implies at least 80% joint power under the planning assumptions. Before launch, use independent pilot variances and simulate the joint decision under correlated endpoints, small-sample critical values, attrition and plausible spillover. Freeze assumptions and simulation code before unblinding.')
head('3.2   /   Analysis and falsification')
para('Analyze by initial assignment regardless of uptake. Estimate each mean paired difference and its paired t interval, with the standard error equal to the sample standard deviation of pair differences divided by the square root of the number of complete pairs. Examine outlying pairs. Supplement with within-pair sign flips under a sharp zero-effect null for water. Report area-weighted estimates as a secondary analysis.')
para('Reconstruct short meter gaps only from independently logged cumulative endpoints. For unresolved primary outcomes, report missingness by arm and analyze complete pairs alongside worst-plausible bounds fixed before allocation. Withhold a success claim if the conclusion reverses. Report grade mix, total harvest, alerts per operating hour, missed faults, labor and cost separately.')
head('References and registration status')
ref(1,'Piaggio et al. (2012). Reporting noninferiority and equivalence trials. JAMA. Methods analogy only.','https://pubmed.ncbi.nlm.nih.gov/23268518/')
ref(2,'Grafton et al. (2018). The paradox of irrigation efficiency. Science 361, 748-750.','https://pubmed.ncbi.nlm.nih.gov/30139857/')
ref(3,'Imai, King and Nall (2009). The essential role of pair matching in cluster-randomized experiments.','https://imai.sites.fas.harvard.edu/research/files/cluster.pdf')
note('Draft for discussion. Registration, site approval, margin selection, local translation and a final power analysis remain outstanding. No treatment effects have been measured.')
end()

shift=json.loads(Path('results/pipes/shift.json').read_text())
pipe_scores=json.loads(Path('results/pipes/scores.json').read_text())
plan=json.loads(Path('results/survey/plan.json').read_text())
ORANGE='#D07A16'
def pictures(items,height,captions=()):
    global y
    gap=10
    width=(WIDTH-gap*(len(items)-1))/len(items)
    for i,name in enumerate(items):
        c.drawImage(f'docs/{name}.jpg',LEFT+i*(width+gap),H-y-height,width,height)
    y+=height+4
    for i,s in enumerate(captions):
        txt(LEFT+i*(width+gap),y+9,s,9.5,'Helvetica-Bold')
    y+=20 if captions else 6
def dots(x,at,r,color):
    c.setFillColor(HexColor(color))
    c.setStrokeColor(HexColor('#FFFFFF'))
    c.setLineWidth(1)
    c.circle(x,H-at,r,fill=1,stroke=1)
def movement():
    global y
    X=lambda v:LEFT+150+v*11.4
    for key,label in [('leak','A leak appears'),('demand','Demand changes'),('layout','Layout changes')]:
        r=shift['all'][key]
        txt(LEFT,y+13,label,10,'Helvetica-Bold' if key=='layout' else 'Helvetica')
        txt(LEFT+88,y+13,f"{r['pairs']} pairs",9,'Helvetica',GRAY)
        c.setStrokeColor(HexColor('#B9BEF5' if key=='layout' else '#D3D5DA'))
        c.setLineWidth(5)
        c.line(X(r['low']),H-y-10,X(r['high']),H-y-10)
        dots(X(r['median']),y+10,4.3,BLUE if key=='layout' else '#5B5E66')
        txt(LEFT+452,y+13,f"{r['median']:.1f} dB",10,'Courier')
        y+=20
    for v in range(0,26,5):
        txt(X(v)-4,y+9,str(v),8.5,'Helvetica',GRAY)
    y+=20
def curves():
    global y
    top,bottom=y+4,y+118
    X=lambda v:LEFT+34+v*56
    Y=lambda v:bottom-v*(bottom-top)
    for v in (0,.25,.5,.75,1):
        c.setStrokeColor(HexColor('#E4E4E4'))
        c.setLineWidth(.6)
        c.line(X(0),H-Y(v),X(6.2),H-Y(v))
        txt(LEFT,Y(v)+3,f'{100*v:.0f}%',8.5,'Helvetica',GRAY)
    c.setStrokeColor(HexColor(INK))
    c.setDash(2,2)
    c.line(X(2),H-Y(1),X(2),H-Y(0))
    c.setDash()
    txt(X(2)+4,Y(1)+8,'Bench limit',8.5,'Helvetica',GRAY)
    for key,color,label in [('single','#777B84','Single listen'),('irrigating',ORANGE,'Irrigating minus rest'),('held',BLUE,'Pressure minus rest')]:
        rows=plan['repeat']
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(1.8)
        if key=='single':c.setDash(4,3)
        path=c.beginPath()
        for i,r in enumerate(rows):
            (path.lineTo if i else path.moveTo)(X(r['repeat']),H-Y(r[key]['located']))
        c.drawPath(path)
        c.setDash()
        for r in rows:dots(X(r['repeat']),Y(r[key]['located']),3.3,color)
        txt(X(6)+10,{'held':Y(.16),'irrigating':Y(.06),'single':Y(-.04)}[key]+3,label,9)
    for v in range(1,7):txt(X(v)-2,bottom+13,str(v),8.5,'Helvetica',GRAY)
    y=bottom+22
def limit(successes,trials,rate):
    """Chance of this many failures or fewer when the true rate is the given one."""
    return sum(math.comb(trials,i)*rate**i*(1-rate)**(trials-i) for i in range(successes+1))
# Acceptance numbers on the work plan. Each keeps the wrong conclusion below 5%.
for allowed,lines in ((0,29),(1,46),(2,61)):
    assert limit(allowed,lines,.1)<.05<limit(allowed,lines-1,.1)
assert .67<limit(0,29,.013)<.7 and .87<limit(1,46,.013)<.89 and plan['repeat'][2]['held']['intact_alarms']==.013
assert 1-limit(14,20,.5)<.05<1-limit(13,20,.5)
CHI=17.708                      # lower 5% point of chi-square with 29 degrees of freedom
assert 1.55<2*math.sqrt(CHI/29)<1.6
per=lambda v:f'{100*v:.0f}%'
def condition(group,field,value):
    return next(r for r in plan[group] if r[field]==value)
splits=[pipe_scores['splits'][k]['nearest'] for k in ('demand','layout','both')]
assert [(s['detected'],s['false_alarms']) for s in splits]==[(32,1),(32,7),(31,8)]
moved=shift['all']
assert (moved['layout_exceeds_leak'],moved['comparisons'])==(29,32)

start('proposal','Let each pipe be its own control','PROPOSAL 03',6)
page('01   /   Research proposal','Let each pipe be its own control','Finding leaks in buried irrigation lines with a low-cost ground recorder and two short recordings. A proposal for growers, engineers and research partners in Tunisia.')
pictures(['survey','survey-rest'],121,['Under pressure. A leak still sounds.','At rest. Everything else remains.'])
note('Design simulation. The recorder is enlarged 2.4 times and the line is shortened. No unit has been built.')
head('Summary')
para('A leak in a buried line wastes water that a grower has paid to pump, and nobody sees it. Acoustic detectors can find leaks, but the ones we trained on one pipe layout failed on another. In 29 of 32 matched comparisons, changing the layout altered the sound more than a leak did.')
para('We propose a survey that never compares one farm with another. A person plants a ground-vibration sensor beside the line and leaves it in place for two recordings. First the line holds pressure with its outlets shut. Then the pressure is released. A leak needs pressure to make noise. Steady background noise is in both recordings and largely cancels in the difference.')
para('We ask for support to build two recorders, test them on a line with controlled leaks and, if they pass, survey farms. Every stage has a stopping rule fixed in advance, and a negative result would be published.')
head('What is different')
para('Pressure changes are already used as an acoustic control on oil pipelines and utility networks, and ground vibration is an active field [5]. Our contribution would be the combination, built from parts a grower group could buy and repair. A brief search found no test of it on irrigation lines. A full review comes first.')
head('Why Tunisia, and why this decision')
para('FAO reports about 390 m³ of renewable water per person in Tunisia in 2020, with about 80% of withdrawals used for irrigation and water stress of 96% in 2019 [1]. These national figures do not tell us how much water leaks from buried farm lines. Stage 3 would record that on every line visited.')
para('The survey informs one decision, where to dig. A person verifies the pipe before any repair.')

page('02   /   Evidence so far','A new layout moved the sound more than a leak','A re-analysis of published recordings from one 47 m PVC rig with two layouts [2].')
head('2.1   /   Detectors did not transfer')
para('We gave a nearest-neighbour classifier 40 laboratory scenarios, 32 with an induced leak and 8 intact. It used pressure sensors, accelerometers and hydrophones.')
table([['Not seen in training','Training scenarios','Leaks detected','False alarms on intact pipe']]+[[n,t,f"{s['detected']} of {s['leaks']}",f"{s['false_alarms']} of {s['controls']}"] for n,t,s in zip(['Demand setting','Pipe layout','Layout and demand'],['30','20','15'],splits)],[0,130,250,350])
para('On a new layout the detector did little better than always signalling a leak. Training sets also shrink from row to row, which may explain part of the drop.')
head('2.2   /   The size of each change')
para('We then measured how far each change moves the same sensors. Every comparison alters one thing. We report the RMS difference across 54 spectral features.')
movement()
note('Figure 1. Points are medians and bars run from minimum to maximum. Exploratory analysis, designed after seeing the transfer result.')
para(f"In {moved['layout_exceeds_leak']} of {moved['comparisons']} matched comparisons, an intact pipe in the other layout differed more than a leaking pipe in the same layout. With the same leak on both layouts it was {moved['check']['same_leak_layout_exceeds']}. Single sensor types vary more. Hydrophones fell from 32 to {shift['hydrophone']['check']['same_leak_layout_exceeds']}. No condition was recorded twice, so ordinary variation is unknown.")
head('2.3   /   An old reference is not enough')
local=pipe_scores['local']['H']
assert (local['detected'],local['false_alarms'])==(19,2)
para('With intact references from the same layout at other demands, the best sensor type found 19 of 32 leaks and raised 2 false alarms in 8. Such a reference still mixes demand with leakage. We therefore propose one taken minutes later, at the same spot, after changing only the valves and pressure.')
note('None of these recordings used a geophone or soil. They motivate the design and cannot validate it.')

page('03   /   Method','Two recordings, one untouched probe','The instrument is simple. The information comes from the order of the valves.')
pictures(['recorder'],160)
note('Figure 2. Exploded view of the proposed kit. A 4.5 Hz vertical geophone, a 24-bit converter, a Raspberry Pi and a battery. The phone starts each capture.')
head('3.1   /   Survey steps')
for i,s in enumerate(['Mark the line every 1.2 m and clear the route for other buried services.',
 '<b>Whole-line check.</b> Shut the outlets with the inlet open. Read the meter and pressure gauge. Steady flow into a closed line points to leakage or a valve that does not seal.',
 'Plant the probe at a marker. Record 60 seconds under pressure.',
 'Shut the inlet and release the pressure. Record 60 seconds at rest. The probe is not touched between the two.',
 'Repeat at each marker. Subtract rest from pressure, then compare every marker with the median of its own line.',
 'Dig at the marker that stands out, if any passes the frozen threshold. Record what is found.'],1):
    para(f'{i}.&nbsp;&nbsp;{s}',11,14.4,4)
y+=5
para('Cycling the valves at every marker takes time. If a survey proves too slow, several probes can record the same two states together.')
head('3.2   /   What must be true')
table([['Assumption','How it could fail','Where it is tested'],
 ['A leak is quiet without pressure','Trapped air or slow drainage','Stage 2, pressure log'],
 ['A sound fitting is quiet without flow','An outlet valve that passes water hisses','Stage 2, noisy fitting'],
 ['The leak reaches the surface','Soil and depth absorb the vibration','Stage 2, distance test'],
 ['Background noise is steady for minutes','Wind, traffic or a pump that cycles','Stages 1-2, repeats']],[0,172,358])

page('04   /   Planning simulation','What the recorder has to achieve','A simulation of 24 m lines sets targets before money is spent. All sound levels are assumed.')
head('4.1   /   Repeatability decides the outcome')
para('We simulated 2,000 lines for each condition, with a leak, with no leak or with a noisy but sound fitting. Each reading rule was tuned to raise an alarm on about one intact line in a hundred, to suit the farm test in Stage 3. A leak is located when the flagged marker is within one spacing of it.')
curves()
note('Figure 3. Simulated share of leaks located against the spread of repeated captures, in dB. Markers every 1.2 m.')
base=condition('repeat','repeat',1.5)
para(f"With a 1.5 dB spread, pressure minus rest locates {per(base['held']['located'])} of simulated leaks. At 2 dB it locates {per(condition('repeat','repeat',2)['held']['located'])} and at 3 dB {per(condition('repeat','repeat',3)['held']['located'])}, which would fail Stage 2 more often than not. Stage 1 therefore measures repeatability first.")
head('4.2   /   Shutting the outlets removes a false signal')
table([['Reading rule at 1.5 dB spread','Leaks located','Alarms, intact line','Alarms, noisy sound fitting']]+[[n,*(per(base[k][f]) for f in ('located','intact_alarms','fitting_alarms'))] for k,n in (('single','One recording while irrigating'),('irrigating','Irrigating minus rest'),('held','Pressure minus rest'))],[0,170,260,362])
para('Irrigating minus rest flags most noisy but sound fittings. Holding pressure avoids this if turbulence stops with the flow. Stage 2 tests that.')
head('4.3   /   Two limits worth knowing now')
loud=lambda v:per(condition('loudness','leak',v)['held']['located'])
space=lambda v:per(condition('spacing','spacing',v)['held']['located'])
para(f'A leak must be loud enough. If it is 5 dB above the quiet background at 1 m, the model locates {loud(5)}. At equal level it locates {loud(0)}, and 5 dB below it {loud(-5)}. Marker spacing of 1.2 m gives {space(1.2)}, 2.4 m gives {space(2.4)} and 4.8 m gives {space(4.8)}. Measured leak noise depends on the pipe, the soil and the sensor [3], so each site needs its own check.')

page('05   /   Work plan','Four stages, each able to stop the next','Thresholds are fixed before the data they judge.')
table([['Stage','Question','Continue only if'],
 ['1  Bench','Does the recorder repeat itself?','Spread at most 2 dB, with 95% confidence'],
 ['2  Test line','Does a known leak stand out?','15 of 20 leaks located, sound fitting silent'],
 ['3  Farms','Does it hold on lines we did not tune on?','No alarm on 29 intact farm lines'],
 ['4  Trial','Do repairs save water and keep yield?','Decision rule in Protocol 02 [4]']],[0,84,290])
head('Stage 1   /   Bench')
para('Inject known signals, measure the noise floor and check for lost samples. Then record 30 independent pairs of captures of an unchanged source, without touching the probe. The limit is 2 dB for the spread of a single capture, which is the spread of the paired differences divided by the square root of two. With roughly normal errors, an observed 1.5 dB or less over 30 pairs keeps the upper 95% limit below 2 dB.')
head('Stage 2   /   Controlled line')
para('Bury a metered PVC line with removable leak points at several depths, plus one sound fitting that is noisy during flow. An assistant sets the leak position from a random list and the surveyor does not know it. Run 20 leak placements and intact runs in random order. Fifteen or more located out of 20 rules out a true rate of one half or below at the 5% level. Any alarm in 20 runs with only the noisy sound fitting, outlets shut, also stops the work. Compare with the single listen, and with the meter check that shows whether a line leaks but not where.')
head('Stage 3   /   Independent farms')
para('Agree the timetable with the growers and freeze the threshold. Each farm line counts once, however many markers it has. Intact status comes from the closed-line meter check and an inspection, both done by someone who has not seen the recordings. With no alarm on 29 intact lines, a true false alarm rate of 10% or more is rejected at the 5% level. One alarm is allowed on 46 lines and two on 61. A survey with the simulated alarm rate of 1.3% would pass on 29 lines about two times in three, and on 46 lines about seven in eight. The sample size is chosen before the visits start. Leaking lines are reported separately, with misses and digs that found nothing.')
head('Stage 4   /   Water and yield')
para('Only a method that passes Stage 3 enters the matched field trial in Protocol 02 [4]. That protocol measures metered water per hectare and marketable yield together. Until then we make no claim about water saved.')

page('06   /   Partnership','What we ask for and what we return','Two kits are a small part. Access, verification and time on site need a budget too.')
head('6.1   /   Equipment')
table([['Item','Planning amount','Basis'],
 ['Geophone, converter and Raspberry Pi','US$84.99 per kit','List prices, to be checked at order'],
 ['Input circuit, case, cable, storage and power','US$40-85 per kit','Allowance'],
 ['Two complete kits','US$250-340','Before shipping, tax and labour'],
 ['Test line, meter, gauge and valves','To be quoted','With the host site']],[0,232,342])
para('Travel, surveyor time, digging, translation and payment for growers are not included. We will cost them with the host and publish the full budget before the first visit.')
head('6.2   /   Partners needed')
para('A host with space for the Stage 2 line and permission to dig. An irrigation engineer who can own the pressure protocol. Growers who will allow a survey of buried lines, starting with those who already plan a repair. An independent verifier.')
head('6.3   /   Risks and safeguards')
para('Digging can damage other services, so each route is cleared first and the grower approves every hole. Closing outlets raises pressure, so the operator confirms the rated limit and watches the gauge. Recordings could pick up footsteps or speech. They are made with consent, checked before release and stripped of exact locations. Growers may withdraw their data before publication.')
head('6.4   /   What will be public')
para('Circuit and case files, acquisition code, the frozen analysis, results from every stage that runs and a survey guide in Arabic, French and English. Raw recordings are shared where the grower agrees. Failed stages are reported too.')
head('References')
ref(1,'FAO. WaPOR, Tunisia country page. AQUASTAT 2020 and FAO 2022 figures.','https://www.fao.org/in-action/remote-sensing-for-water-productivity/country-activities/tunisia/')
ref(2,'Aghashahi, Sela and Banks (2022). Leak simulations in a testbed. doi:10.17632/tbrnp6vrnj.1, CC BY 4.0.','https://doi.org/10.17632/tbrnp6vrnj.1')
ref(3,'Scussel et al. (2023). Key factors that influence the frequency range of measured leak noise. Acoustics 5(2).','https://doi.org/10.3390/acoustics5020029')
ref(4,'Project ALMA. Protocol 02, analysis code, simulation and 3D recorder.','https://github.com/Wassimply/project-alma')
ref(5,'Leak localization in buried pipes using frequency-band energy features. Acoustics 8(3), 46.','https://www.mdpi.com/2624-599X/8/3/46')
end()
