"""Build the Study 05 working paper offline from published aggregate tables.
Run from the project root with ReportLab 4, FontTools, Brotli and Poppler.
"""
import json
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from subprocess import run

from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from mark import mark

for name, weight in [('Body',400), ('Bold',630), ('Head',550), ('Mono',440)]:
    face='GeistMono' if name=='Mono' else 'Geist'
    font=Font('public/fonts/'+face+'-Variable.woff2',recalcTimestamp=False)
    font.flavor=None
    instantiateVariableFont(font,{'wght':weight},inplace=True)
    for item in font['name'].names:
        if item.nameID in (1,4,6,16):
            item.string='ALMA'+name
    buf=BytesIO()
    font.save(buf)
    buf.seek(0)
    pdfmetrics.registerFont(TTFont(name,buf))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold')
def read(key):
    return json.loads(Path('results/groundwater/landscape/'+key+'.json').read_text())

flow, audit, data = map(read, ('flow','checks','paper'))
dry_sets=json.loads(Path('results/groundwater/arid/sealed.json').read_text())['sets']
dry=dry_sets['drylands']
assert dry['wells']==15953 and [round(i,1) for i in dry['new_minus']['new - study05'][:3]]==[1.0,0.1,2.1]
rank, gain, areas = data['ranking'], data['gain'], data['regions']
geo, top = data['geography'], data['shortlist']
assert [round(i,1) for i in gain['earlier']] == [4.3,2.1,6.4]
assert data['pairs']==833721 and data['audit']['training_eligible']==107076
assert (top['new']['high'],top['earlier']['high'],top['new']['n'])==(104,76,302)
assert sum(a['ranking']['new']>a['ranking']['earlier'] for a in areas.values())==9
assert audit['full']['all_20_gpm']==627 and data['audit']['zero_test_flows']==18
assert len(geo['orange_cells'])==27 and geo['orange_n']==831
title='Groundwater Prospectivity Mapping with SI and Earth Observation'
subtitle='An AI study of well yield across ten New York survey areas'
path=Path('output/pdf/ALMA-prospectivity.pdf')
repo='https://github.com/Wassimply/project-alma'
site='https://wassimply.github.io/project-alma/'
blue,ink,gray,rule='#2E3AE8','#171818','#51565F','#D9DCE5'
W,H=A4
L,R=43,W-43
D=R-L
c=Canvas(str(path),pagesize=A4,invariant=1,pageCompression=1)
c.setTitle(title)
c.setAuthor('Wassim Zoghlami')
c.setSubject(subtitle)
c.setKeywords('Groundwater, AI, SI, Earth observation, spatial validation, MENA')
num=0
def text(x,y,s,size=10,font='Body',color=ink,anchor='left'):
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[anchor](x,H-y,str(s))
def line(x,y,x2,y2,color=rule,weight=.6):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.line(x,H-y,x2,H-y2)
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def point(x,y,col,r=3.2):
    c.setFillColor(HexColor(col))
    c.circle(x,H-y,r,stroke=0,fill=1)
def link(x,y,s,url,size=9):
    text(x,y,s,size,'Head',blue)
    c.linkURL(url,(x,H-y-3,x+pdfmetrics.stringWidth(s,'Head',size),H-y+size+1),relative=0)
def para(s,size=10.6,lead=15.6,color=ink,gap=9,width=D,face='Body'):
    global y
    p=Paragraph(s,ParagraphStyle('p',fontName=face,fontSize=size,leading=lead,
                                  textColor=HexColor(color),splitLongWords=0))
    _,h=p.wrap(width,900)
    y+=h
    p.drawOn(c,L,H-y)
    y+=gap
def note(s):
    para(s,9,12.8,gray,10)
def head(s):
    global y
    y+=14
    text(L,y,s,14.4,'Bold')
    y+=8
def label(s):
    global y
    y+=10
    text(L,y,s,8.8,'Mono',blue)
    y+=10
def table(headers,rows,positions,h=23,accent=-1):
    global y
    for i,row in enumerate([headers]+rows):
        line(L,y,R,y)
        for j,(x,s) in enumerate(zip(positions,row)):
            font='Head' if not i or not j else 'Mono'
            col=gray if i==0 else blue if i-1==accent else ink
            text(L+x,y+h*.65,s,8.9 if not i else 9.6,font,col,'right' if j else 'left')
        y+=h
    line(L,y,R,y)
    y+=10
def page(name,heading=''):
    global y,num
    if num:
        end()
    num+=1
    c.bookmarkPage('p'+str(num))
    c.addOutlineEntry(heading or title,'p'+str(num))
    mark(c,L,H-43,17)
    text(L+23,40,'ALMA',13,'Bold')
    text(R,39,'STUDY 05   /   '+name.upper(),8.6,'Mono',blue,'right')
    line(L,53,R,53)
    y=72
    if heading:
        para(heading,23.5,27,ink,17,face='Head')
def end():
    print('Page',num,'content ends at',round(y))
    assert y<=790, (num,y)
    line(L,795,R,795)
    link(L,813,'Project ALMA',site)
    text(L+73,813,'Working paper    /    December 2026',8.2,'Mono',gray)
    text(R,813,f'{num:02d}    /    10',8.5,'Mono',gray,'right')
    c.showPage()
def interval(a):
    return f'{a[1]:.1f} to {a[2]:.1f}'

page('Working paper')
y=85
para('Groundwater Prospectivity Mapping<br/>with SI and Earth Observation',27.8,32.5,ink,13,face='Head')
para(subtitle,15,20,blue,15,face='Head')
link(L,y+11,'Wassim Zoghlami','https://www.linkedin.com/in/wassimzoghlami/',11)
text(L+106,y+11,'Project ALMA   /   Open research for water security in MENA',9.6,'Body',gray)
y+=34
line(L,y,R,y)
y+=13
label('ABSTRACT')
para('Can landscape data help rank prospective well sites when nearby pumping records are scarce? We evaluated this question retrospectively using reported discharge at <b>3,016 existing wells</b> in New York State. We excluded training wells within 1.25 km of test wells. Within each of ten survey areas, we compared wells with different reported flows. A tree ensemble using terrain, drainage, geology, aquifer maps and satellite features correctly ordered <b>56.0%</b> of pairs. A model using location and surface geology scored <b>51.8%</b>. The paired gain was 4.3 percentage points (95% spatial bootstrap interval 2.1 to 6.4).')
para('The landscape model placed 104 wells reporting at least 20 US gallons per minute in its top 302, compared with 76 for the baseline. The small improvement from annual satellite embeddings alone remained uncertain. Performance weakened for wells less than 1 km apart. These results support testing a regional screening method in Tunisia. They leave open whether the approach can locate usable fresh water at undrilled sites.')
y+=9
label('FIGURE 1   /   SHARE OF WELL PAIRS ORDERED CORRECTLY')
xaxis=lambda v:L+166+(v-48)*21
for v in [48,50,52,54,56,58,60]:
    xx=xaxis(v)
    line(xx,y+4,xx,y+107,'#8D96B3' if v==50 else '#E6E8EF')
    text(xx,y+120,str(v)+'%',8.4,'Mono',gray,'center')
for i,(key,lab) in enumerate([('earlier','Location + surface geology'),('new_no_satellite','Landscape without embeddings'),('new','Full landscape model')]):
    col=blue if i==2 else gray
    yy=y+19+35*i
    v,lo,hi=rank[key]
    text(L,yy+3,lab,9.4,'Head',col)
    line(xaxis(lo),yy,xaxis(hi),yy,col,1.6)
    for b in [lo,hi]:
        line(xaxis(b),yy-3,xaxis(b),yy+3,col,1.1)
    point(xaxis(v),yy,col,4.3)
    text(R,yy+4,f'{v:.1f}%',11,'Mono',col,'right')
y+=137
note('Dots show pair-weighted concordance across 833,721 comparisons. Lines show 95% intervals from 4,000 spatial resamples. Random ordering averages 50%. The landscape models both include satellite-derived elevation.')
y+=6
line(L,y,R,y)
y+=10
note('<b>Terminology.</b> SI means Super Intelligence in the terminology of US Executive Order 14434 [1]. AI means artificial intelligence. Both labels refer here to the same machine-learning methods. The study evaluates specific tree models and makes no claim about general intelligence.')
link(L,y+12,'Interactive results',site+'study-05.html')
link(L+113,y+12,'Methods and code',repo+'/tree/main/research/landscape')
link(L+231,y+12,'Data tables',repo+'/tree/main/results/groundwater/landscape')
y+=20

page('Research design','1. What can a map predict?')
para('A community deciding where to investigate groundwater needs to know which sites warrant a closer look. The presence of an existing well is a poor answer on its own. Drillers may have chosen that location for access, demand or prior geological knowledge. Two places with wells can also produce very different amounts of water.')
para('Here, prospectivity means the relative likelihood of <b>higher reported discharge among recorded wells in the same area</b>. A useful ranking might improve the composition of a shortlist even when the absolute flow of an individual well is hard to predict. Water quality, cost, sustainable abstraction and dry-hole risk require separate measurements.')
head('1.1   Why geography matters')
para('Earlier ALMA work in South Australia showed how well location alone could distinguish higher-yield wells [2]. Fildes and colleagues combined local expertise and geospatial data for a semi-arid fractured-rock region [3]. Both motivate a stronger comparison than chance. We ask what the landscape adds when the baseline already knows the well location and mapped surface geology.')
para('Spatially close observations often share information. A random train-test split can therefore address a different use case from prediction in an unsampled area [4]. We define test regions before comparing outcomes and put a buffer around every test well. The regions are survey footprints. They can cross hydrogeological boundaries.')
head('1.2   From the state registry to the evaluation sample')
para('We took New York State well records with reported yield-test discharge and geographic position [5]. The pipeline removes repeated well identifiers and projects coordinates into UTM zone 18N. For each well we find the nearest station from ten US Geological Survey field surveys [6]. The station determines the test area. Its vibration record never enters the primary prediction.')
label('TABLE 1   /   SAMPLE ACCOUNTING')
table(['Stage','Wells','Rule'],[
 ['Eligible inventory','110,636','Unique well identifiers'],
 ['Held out for evaluation','3,016','Within 5 km of a survey station'],
 ['Excluded buffer','543','Within 1.25 km of a test well'],
 ['Training pool','107,077','Remaining records'],
 ['Eligible for fitting','107,076','Discharge from 0 to 5,000 US gal/min']
], [0,233,508],22,1)
note('The buffer applies only outside the test set. One training record reported 10,000 US gal/min. The earlier study plan counted the training pool before the flow filter. No test record was dropped for its discharge.')
para('Median test discharge was 9 US gal/min. Eighteen records reported zero. A zero can have several explanations in an administrative dataset. Without verified drilling outcomes, we cannot classify these as dry holes or estimate a discovery rate.')

page('Methods','2. A ranking model for existing wells')
para('Both methods learn from the same training outcomes. The response is the natural logarithm of one plus average test discharge in US gallons per minute. This transformation compresses the influence of high flows while preserving their order. Neither well depth nor the result of a pumping test at the target site is a predictor.')
label('TABLE 2   /   INPUTS TO THE FULL MODEL')
table(['Feature family','Count','Examples'],[
 ['Position','2','Projected east and north coordinates'],
 ['Terrain','58','Slope, relative height and valley shape'],
 ['Geology and aquifer maps','29','Surface material, bedrock and distances'],
 ['Drainage','14','Stream distance and relative height'],
 ['Annual Earth observation','128','64 local features and 64 spatial means'],
 ['Full model','231','All five families']
], [0,217,508],22,5)
head('2.1   Two different uses of satellite data')
para('The Copernicus GLO-30 surface model supplies elevation [7]. Terrain summaries span roughly 300 m to 8 km. A drainage network derived on a 90 m grid uses upstream catchment thresholds of 1, 10, 100 and 1,000 km². Geological layers are rasterised at 60 m. Some aquifer polygons already encode potential yield [8]. The model can therefore inherit prior hydrogeological knowledge.')
para('A second input describes surface conditions in 2018 using annual AlphaEarth embeddings [9]. We sample a 40 m overview and average a 7 by 7 grid of samples spaced 80 m apart around the site. At 87 test wells the first point component is missing. LightGBM handles missing values internally. The extra-trees model substitutes zero. The imagery can postdate drilling, so this design cannot establish pre-drilling performance.')
head('2.2   Learning and combining the scores')
para('The baseline uses 13 surface classes and two coordinates in a LightGBM regressor [10] with 150 trees, up to 16 leaves, a minimum of 200 records per leaf and a 0.05 learning rate. The full model pairs a 1,200-tree LightGBM regressor (63 leaves, minimum 60 records, rate 0.025) with 300 extremely randomised trees [11] with a minimum leaf size of five. Each uses a 20% feature fraction.')
para('We standardise each model’s predictions across the prediction batch, then sum them with equal weights. No test outcomes enter that step. The batch affects the relative scaling of the models, so prospective use would require a fixed reference distribution. The combined score orders sites and has no flow units.')
note('Development used five folds of 20 km squares and a 1.25 km exclusion distance. Model selection used development records. Section 6 separates the original comparison from new checks using the same test outcomes.')

page('Results','3. The gain across ten survey areas')
para('We compare every pair in the same area with unequal discharge. A correct ordering earns one point, a reversed ordering earns zero and tied predictions earn half a point. The primary score divides total points by total comparable pairs, giving more weight to areas with more pairs. A random ranking averages 50%.')
para('The two models saw the same 3,016 test wells. Their scores rose from 51.76% to 56.01%, a difference of 4.25 percentage points before rounding to one decimal. Nine areas improved. Franklin declined. The largest increase came from the smallest sample, New York City and Long Island, with only 31 wells.')
label('FIGURE 2   /   WITHIN-AREA CONCORDANCE')
def region_plot():
    global y
    scale=lambda v:L+220+(v-44)*8.9
    for i,(lab,col) in enumerate([('Baseline',gray),('Landscape',blue)]):
        point(L+4+80*i,y+5,col)
        text(L+13+80*i,y+8,lab,9,'Head',col)
    y+=26
    text(L,y,'Survey area',8.5,'Head',gray)
    for x,lab in [(L+136,'Wells'),(L+198,'Pairs'),(R-42,'Base'),(R,'Full')]:
        text(x,y,lab,8.5,'Head',gray,'right')
    for v in [45,50,55,60,65]:
        text(scale(v),y,f'{v}%',8,'Mono',gray,'center')
        line(scale(v),y+7,scale(v),y+246, '#A4AABE' if v==50 else '#E5E7EF')
    y+=6
    for name,a in sorted(areas.items(),key=lambda kv:-kv[1]['wells']):
        line(L,y,R,y,'#E3E5EB',.45)
        y+=15
        text(L,y,'NYC + Long Island' if name=='nyc_longisland' else name.title(),9.5,'Head')
        text(L+136,y,a['wells'],9,'Mono',gray,'right')
        text(L+198,y,f"{a['pairs']:,}",9,'Mono',gray,'right')
        v=a['ranking']
        line(scale(v['earlier']),y-3,scale(v['new']),y-3,'#A6ADCB',1.7)
        for key,col,right in [('earlier',gray,R-42),('new',blue,R)]:
            point(scale(v[key]),y-3,col,2.9)
            text(right,y,f"{v[key]:.1f}",9.5,'Mono',col,'right')
        y+=9
    line(L,y,R,y)
    y+=9
region_plot()
note('Areas are named for the surveys that define them. Each pair belongs to a single area. Individual area estimates are descriptive. A large pair count does not imply that those pairs are independent.')
head('3.1   How much does the largest area matter?')
para(f"Orange supplied 432,784 pairs, or 51.9% of the total. Omitting Orange reduced the gain to 2.9 points (95% interval 0.8 to 5.0). Giving each survey area equal weight instead of each pair yielded {data['equal_area']['earlier']:.1f}% for the baseline and {data['equal_area']['new']:.1f}% for the landscape model. These checks address different questions about the geographical mix of the test set.")
para('For uncertainty, we resampled occupied 2.5 km squares with replacement within each area, keeping both models together. Each pair receives the product of its two wells’ resampling weights. Percentiles 2.5 and 97.5 across 4,000 draws give the interval. This holds training and survey-area selection fixed. It does not quantify uncertainty about transfer to another country.')

page('Spatial diagnostics','4. How local is the ranking signal?')
para('Two wells in one survey area can be many kilometres apart. We therefore split the comparisons by distance after seeing the main result. About three quarters of pairs were at least 5 km apart. The closest pairs are a better test of local discrimination, though even these wells need not represent alternative sites on the same property.')
label('TABLE 3   /   DISTANCE BETWEEN TEST WELLS')
table(['Separation','Pairs','Baseline','Landscape','Gain, points'],[
 [s,f"{a['pairs']:,}",f"{a['earlier']:.1f}%",f"{a['new']:.1f}%",f"{a['new']-a['earlier']:+.1f}"]
 for s,a in zip(['Under 1 km','1 to under 5 km','5 km and above'],geo['bands'])],
 [0,187,292,406,508],22)
note('These are exploratory comparisons of different sets of pairs. Their geological and regional composition also changes with distance. The pattern cannot establish that distance caused the difference.')
label('FIGURE 3   /   ORANGE SURVEY AREA  ·  SAME CELLS IN ALL THREE PANELS')
def grids():
    global y
    palette=['#DAE0FB','#8292F5','#2E3AE8']
    for panel,name in enumerate(['Baseline rank','Landscape rank','Observed flow rank']):
        x=L+(panel+.5)*D/3
        text(x,y+10,name,10.4,'Head',ink,'center')
        for i,j,*v in geo['orange_cells']:
            xx,yy=x-52+i*13,y+23+j*13
            # Only cells with at least ten wells appear. Label the upper third.
            band=int((v[panel]-1)//9)
            rect(xx,yy,12,12,palette[band])
            if band==2:
                point(xx+6,yy+6,'#FFFFFF',1.45)
    y+=226
    for i,name in enumerate(['Lower third','Middle third','Upper third']):
        x=L+107+i*106
        rect(x,y-9,10,10,palette[i])
        if i==2:
            point(x+5,y-4,'#FFFFFF',1.45)
        text(x+16,y,name,9,'Head',gray)
    y+=15
grids()
note('North is up. Each coloured square spans 2.5 km per side. We retained 27 cells with at least ten test wells each (831 wells). Blank space is unscored. For each panel we ranked the 970 Orange wells, averaged percentile ranks within each retained cell, then divided the 27 cell means into thirds. The map shows aggregated observations without individual well locations.')
cells=geo['orange_cells']
hit=sum(row[3]>18 and row[4]>18 for row in cells)
base_hit=sum(row[2]>18 and row[4]>18 for row in cells)
head('4.1   Reading the map')
para(f'The landscape model placed {hit} of the nine highest observed cells in its upper third. The baseline placed {base_hit} there. This local example illustrates why a regional gain can coexist with substantial disagreement on the map. We selected Orange for its sample size. The panel is a retrospective diagnostic and supplies no predictions for blank cells or undrilled locations.')

page('Selection','5. What changes on a shortlist?')
para('The study plan specified a second way to read the rankings. Within each area we retained the highest-scoring tenth of wells, rounding the count to the nearest whole well. We pooled the ten lists. The baseline and landscape models therefore selected the same number of wells from every area. Each had 302 places to fill.')
label('FIGURE 4   /   SHARE REPORTING AT LEAST 20 US GALLONS PER MINUTE')
def bars():
    global y
    x=L+150
    for i,(s,k,n) in enumerate([('All test wells',627,3016),('Baseline shortlist',76,302),
                                 ('Landscape shortlist',104,302)]):
        col=blue if i==2 else gray
        text(L,y+14,s,10.5,'Head',col)
        rect(x,y+3,260,13,'#EFF0F5')
        rect(x,y+3,260*(k/n)/.4,13,col)
        text(R,y+14,f'{k:,}/{n:,}   {100*k/n:.1f}%',9.5,'Mono',col,'right')
        y+=32
    for p in range(0,41,10):
        text(x+p*6.5,y,f'{p}%',8,'Mono',gray,'center')
    y+=15
bars()
note('The 20 US gal/min threshold is about 1.26 litres per second. This reporting threshold was specified for the New York study. A local partner would need to define a suitable threshold for each intended use.')
head('5.1   What the difference means')
para(f"The landscape shortlist contained <b>28 more high-flow records</b> than the baseline shortlist, a difference of 9.3 percentage points. The two lists shared {data['overlap']} wells. The overall pool contains both lists. Neither comparison is a trial of how many additional successful boreholes a field crew would drill.")
label('TABLE 4   /   DISTRIBUTION OF REPORTED FLOW')
table(['Group','Wells','Below 3','At least 20','Median'],[
 ['All test wells','3,016','11.5%','20.8%','9'],
 ['Baseline shortlist','302','12.6%','25.2%','10'],
 ['Without image embeddings','302','7.9%','32.8%','12'],
 ['Full landscape shortlist','302','7.9%','34.4%','15']
],[0,241,327,429,508],22,3)
note('Thresholds and medians are in US gal/min. Each row describes the flows reported by drillers. The cutoff for inclusion in a shortlist depends only on the model score and survey area.')
head('5.2   A promising concentration with substantial misses')
para('Of the 302 wells on the landscape shortlist, 198 were below the high-flow threshold. The list captured 104 of the 627 high-flow records in the test set, or 16.6%. A shortlist that concentrates a larger share of strong wells still leaves most of them outside the selection.')
para('This trade-off matters for a water agency. A limited survey budget may favour a short list. A programme trying to avoid overlooking productive sites needs a different criterion. Neither objective can be optimised from this single threshold without a fresh evaluation.')

page('Robustness','6. Which information helped?')
para('The main comparison changes both the input data and the learning algorithm. We refitted both models from cached features and recovered the saved scores to within 0.000001 per well. We then ran additional comparisons on the same outcomes. These checks help explain the original result. They do not constitute a second independent test.')
label('TABLE 5   /   PAIRED DIFFERENCES FROM THE LOCATION AND SURFACE GEOLOGY BASELINE')
keys=['new','new_no_satellite','matched_baseline','no_aquifer','global_inputs']
names=['Full landscape model','Without annual embeddings','Ensemble on baseline inputs','Without aquifer distances','Globally available inputs']
table(['Model','Correct','Gain, points','95% interval'],[
 [name,f"{rank[key][0]:.1f}%",f"{data['versus_baseline'][key][0]:+.1f}",interval(data['versus_baseline'][key])]
 for name,key in zip(names,keys)],[0,291,390,508],23,0)
note('The first two rows use saved predictions. The last three are exploratory refits. Intervals use the same 4,000 paired resamples as Figure 1. They are nominal intervals without correction for multiple comparisons.')
head('6.1   Holding the learner or the inputs fixed')
para('Using the full ensemble with only the 15 baseline inputs scored 51.2%. With all 231 inputs the same learning procedure scored 56.0%, a paired difference of 4.8 points (2.3 to 7.2). This comparison supports the added information in the landscape features. It cannot tell us which individual terrain or drainage variable drove the gain.')
para('Removing the four aquifer distances retained a 3.5-point gain over baseline. Adding them back changed the score by 0.71 points (-0.02 to 1.45). Annual embeddings added 0.77 points (-0.22 to 1.74) relative to the otherwise identical landscape model. Both intervals include zero. A model without local maps or position still scored 54.2%, using only terrain, drainage and annual embeddings. Its training and evaluation were both in New York.')
head('6.2   Where local records are available')
para('Averaging log(1 + flow) for the five nearest training wells correctly ordered 50.8% of pairs. Allowing the five nearest <b>other test wells</b> to supply their known flows raised that score to 61.3%. The latter is a different task. It describes local interpolation with access to outcomes inside the study area. A field evaluation should include that comparison wherever existing local records permit it.')
head('6.3   What survives stricter checks?')
para('Older ALMA files contained 944 test outcomes even though the training pipeline excluded their wells. On the other 2,072 wells the score rose from 49.7% to 54.9% (gain 5.2 points, interval 2.6 to 8.0). Using 5 km bootstrap blocks for the full cohort gave a gain interval of 2.2 to 6.3 points across 131 occupied area-blocks.')

page('Discussion','7. From New York to a test in Tunisia')
para('The most promising result for water security in the Middle East and North Africa is the performance of the model that uses globally available data. Its 54.2% concordance is modest. It gives field partners a specific, reproducible starting point even where detailed local maps are unavailable. Transfer to a new hydrogeological setting remains an open question. Section 8 reports a first follow-up in South Australian drylands [13].')
head('7.1   What the model can miss')
para('<b>Site selection.</b> Existing wells represent places someone chose to drill and report. The archive cannot tell us how many untested locations would have produced water. Screen placement, well construction and test duration can change the reported discharge. The model may learn drilling practice alongside geology.')
para('<b>Timing and geography.</b> Elevation, geological maps and imagery differ in age and resolution. Some layers may incorporate information collected after a well was completed. Spatial buffering reduces proximity to training wells but cannot remove every historical dependency. Neither geographic resampling nor more model runs can settle this problem.')
para('<b>Ground sensing.</b> The survey stations define areas for this paper. A separate exploratory check on 60 matched sites found that adding a vibration-based thickness estimate reduced concordance from 69.6% to 62.7% [12]. The main flow result does not validate the proposed sensor. The companion depth and resonance comparisons missed their planned criteria.')
head('7.2   A proposed field comparison')
para('<b>Before drilling.</b> Agree with Tunisian partners on useful flow, acceptable salinity, reachable depth and a common pumping protocol. Define candidate areas, record which sites crews would choose independently and archive only the geospatial layers available on that date.')
para('<b>Before scoring.</b> Hold an entire basin out of model selection. Compare local expert rankings, a nearby-well rule, the globally available model and a locally calibrated version. At a subset of the same sites, collect co-located three-axis measurements. Freeze each prediction before the drilling log becomes available.')
para('<b>After drilling.</b> Record dry, saline and productive outcomes, including failed attempts and missing tests. Compare the fraction meeting all agreed criteria under the same survey budget. Report uncertainty by geographic block and account for which sites were actually drilled. Publish all outcomes in aggregate with partner consent.')
head('Conclusion')
para('Landscape data improved the ranking of reported well flow in this New York sample. The next question is whether the improvement changes which sites a field team would investigate and how often those sites supply usable water.')

page('Follow-up','8. A sealed test in South Australian drylands')
label('ADDED 28 DECEMBER 2026   /   STUDY 06')
para('After this paper was first released we tested the approach in a drier setting with open drilling records. We divided 107,146 South Australian well records by position into 50 km squares, developed on 241 squares and scored once on 88 sealed squares. A further 88 squares remain unread. Predictions were frozen before scoring. The outcome was reported yield. The measure is the share of well pairs ranked correctly inside a square, with squares resampled whole.')
label('TABLE 6   /   15,953 SEALED DRYLAND WELLS IN 49 SQUARES')
dm=dry['methods']
table(['Method','Correct','95% range','Top picks'],[
 [name,f"{dm[k]['inside']:.1f}%",f"{dm[k]['low']:.1f} to {dm[k]['high']:.1f}",f"{dm[k]['top_tenth_in_best_fifth']:.1f}%"]
 for name,k in [('New York model, applied unchanged','ny_transfer'),('Position only','position'),('Study 05 recipe, retrained locally','study05'),('Extended method','new')]],[0,291,410,508],23,3)
note('Drylands have an aridity index below 0.5. Top picks is the share of wells ranked in the best tenth of a square that fall in the best fifth of that square by reported yield. About 21% would do so by chance.')
head('8.1   What transferred')
d=dry['new_minus']['new - study05']
ar=dry_sets['arid (index under 0.2)']
para(f"The model trained in New York did not transfer. The recipe did: retrained on local wells it scored {dm['study05']['inside']:.1f}%, two points above position alone. An extended method added airborne geophysics, relief measured over 10 to 50 km, state geology, a more robust learner and rock attributes assigned by blinded AI readers. It gained <b>{d[0]:.1f} point</b> over the Study 05 recipe ({d[1]:+.1f} to {d[2]:+.1f}).")
head('8.2   What limits the result')
para(f"An independent check reproduced each score and found the gain fragile. Three squares hold half the wells. Without the largest, the gain is 0.9 points and its range includes zero. Most scored wells lie in semi-arid farming country. On the {ar['wells']:,} wells with an aridity index below 0.2, the extended method scored {ar['methods']['new']['inside']:.1f}% ({ar['methods']['new']['low']:.1f} to {ar['methods']['new']['high']:.1f}). One training seed was used.")
sat=dry['new_minus']['new_plus_satellite - new']
late=dry_sets['drylands, drilled 2019 or later']['new_minus']['new_plus_satellite - new']
para(f"Annual image embeddings from 2018 added {sat[0]:.1f} points overall. On wells drilled in 2019 or later they added {late[0]:.1f} ({late[1]:+.1f} to {late[2]:+.1f}). Imagery may record irrigation from bores that already exist. We kept it out of the main method. Seasonal vegetation cover gave no reliable gain.")
para('For the Tunisian comparison this argues for local training records, a test in the driest candidate areas, and a comparison with nearby wells wherever they exist. The follow-up does not show that the method works in the Middle East and North Africa.')

page('Documentation','9. Sources and reproducibility')
para('The original plan was recorded locally and later published with corrections [12]. Its timing was never independently registered. The flow endpoint was one of three planned questions. This paper reports the flow analysis and distinguishes subsequent checks from the original result.')
label('REFERENCES   /   SELECT A BLUE SOURCE TO OPEN IT')
refs=[
 ('Executive Order 14434 (2026)', 'Inaugurating the Era of Super Intelligence. 29 September, section 2. US Government Publishing Office.','https://www.govinfo.gov/content/pkg/DCPD-202600656/html/DCPD-202600656.htm'),
 ('Zoghlami, W. (2026)', 'Where the Wells Already Are. Project ALMA working paper on position-only baselines and planned groundwater tests.',repo+'/blob/main/output/pdf/ALMA-groundwater.pdf'),
 ('Fildes, S. G. et al. (2025)', 'Groundwater potential mapping in a semi-arid fractured rock region. Applied Water Science 15, 86. doi.org/10.1007/s13201-025-02407-3','https://doi.org/10.1007/s13201-025-02407-3'),
 ('Roberts, D. R. et al. (2017)', 'Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40, 913-929. doi.org/10.1111/ecog.02881','https://doi.org/10.1111/ecog.02881'),
 ('New York State DEC', 'Water Wells, Beginning 2000. NY Open Data, 6gke-uhe4. The outcome is yield_test_average_discharge.','https://data.ny.gov/d/6gke-uhe4'),
 ('US Geological Survey', 'New York passive seismic survey locations. ALMA station catalogue with ScienceBase item identifiers for the ten test surveys.',repo+'/blob/main/research/landscape/stations.py'),
 ('Copernicus DEM', 'Global 30 m digital surface model, GLO-30. Copernicus Data Space Ecosystem. Terrain and derived drainage.','https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM'),
 ('NYS Museum and USGS', 'Surficial and bedrock sheets, fault traces and upstate unconsolidated aquifer maps. See the source manifest for the layer endpoints.',repo+'/blob/main/research/landscape/sources.py'),
 ('Google DeepMind', 'Satellite Embedding V1, annual collection. 2018 embeddings sampled through the Source Cooperative TGE-Labs archive.','https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL'),
 ('Ke, G. et al. (2017)', 'LightGBM: A Highly Efficient Gradient Boosting Decision Tree. Advances in Neural Information Processing Systems 30.','https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html'),
 ('Geurts, P., Ernst, D. and Wehenkel, L. (2006)', 'Extremely randomized trees. Machine Learning 63, 3-42. doi.org/10.1007/s10994-006-6226-1','https://doi.org/10.1007/s10994-006-6226-1'),
 ('Project ALMA (2026)', 'Study 05. Landscape study plan, results, corrections and companion ground-motion analysis. New York State.',repo+'/tree/main/research/landscape'),
 ('Project ALMA (2026)', 'Study 06. Dryland plan, sealed scores and independent check. Well records from WaterConnect, Government of South Australia.',repo+'/tree/main/research/arid')]
for i,(author,desc,url) in enumerate(refs,1):
    para(f'<a href="{url}" color="{blue}"><b>[{i}] {author}.</b></a> {desc}',9.4,12.8,gap=7)
line(L,y+3,R,y+3)
y+=14
label('RESEARCH RECORD')
note('Notebook 10 checks aggregate counts offline. The full analysis requires the original cache, including well records and feature grids. The project publishes code, aggregate scores and grouped map cells. It withholds individual coordinates. The frozen prediction file is identified by its SHA-256 digest below.')
text(L,y+5,'0a2c5ad6a69b2642329ea0b0c1cb6d4e77d8175277f5af1692c7404e666b3ca6',8.4,'Mono',gray)
y+=19
link(L,y+5,'Study plan',repo+'/blob/main/research/landscape/PLAN.md')
link(L+92,y+5,'Notebook 10',repo+'/blob/main/notebooks/10_landscape.ipynb')
link(L+198,y+5,'Refits and checks',repo+'/blob/main/research/landscape/paper_checks.py')
link(L+327,y+5,'Aggregate results',repo+'/blob/main/results/groundwater/landscape/paper.json')
y+=21
note('AI assistance was used to prepare code, run statistical checks and draft this paper. The well rankings came from the tree models described in Section 2. Project ALMA releases this manuscript as a working paper.')
end()
assert num==10
c.save()
copyfile(path,'docs/'+path.name)
run(['pdftoppm','-f','1','-l','1','-singlefile','-scale-to','877','-jpeg','-jpegopt','quality=92',str(path),'docs/prospectivity'],check=True)
