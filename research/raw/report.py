"""Build an aggregate-only figure plus an executed notebook. No network calls."""
from build import OUT, C, json, np, cohort, blocks
from score import compare
from evaluate import astra
import nbformat as nb
from nbclient import NotebookClient
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import hashlib

ROOT=OUT.parents[2]

def audit():
    d=cohort()
    folds=blocks(d)
    old=astra(d,folds)[0]
    original={k:compare([(d.gpm.values[t],p[t]) for _,t in folds.values()]) for k,p in old.items()}
    (OUT/'previous.json').write_text(json.dumps(original,indent=2)+'\n')
    inputs={}
    for p in sorted(C.iterdir()):
        if p.suffix in ('.csv','.zip'):
            with p.open('rb') as src:
                inputs[p.name]=hashlib.file_digest(src,'sha256').hexdigest()
    (OUT/'sources.json').write_text(json.dumps(inputs,indent=2)+'\n')

def plot():
    study,local=[json.loads((OUT/(k+'.json')).read_text()) for k in ['summary','local']]
    fig,axs=plt.subplots(1,2,figsize=(12,5.7),gridspec_kw={'width_ratios':[1,1.04]})
    for ax in axs:
        ax.axvline(50,color='#737474',ls=':',lw=1.4)
        ax.spines[:].set_visible(False)
        ax.set_xlim(15,85)
        ax.set_xticks([20,35,50,65,80],['20%','35%','50%','65%','80%'])
        ax.tick_params(length=0,pad=7,labelsize=10)
        ax.grid(axis='y',color='#e8e8e8')
        ax.set_axisbelow(True)
    vals=study['tug']['results']
    for i,key in enumerate(['geo','geo_rain','raw','geo_raw','geo_raw_rain']):
        score=100*vals[key]['concordance']
        axs[0].scatter(score,i,color='#2E3AE8',s=58)
        axs[0].text(score+2,i,f'{score:.1f}%',va='center',fontsize=10)
    axs[0].set_yticks(range(5),['Geo','Geo + rain','Audio','Geo + audio','Geo + audio + rain'])
    axs[0].set_ylim(4.6,-.6)
    for i,k in enumerate(['tug','spring','oneonta']):
        for j,(data,key,color) in enumerate([(study,'raw','#2E3AE8'),(local,'mapped_rain','#171818'),(local,'blend','#118370')]):
            v=data[k]['results'][key]['concordance']*100
            y=i+.22*(j-1)
            axs[1].scatter(v,y,color=color,s=44)
            axs[1].text(v+2,y,f'{v:.1f}%',va='center',fontsize=9,color=color)
    axs[1].set_yticks(range(3),['Tug Hill (20)','Springville (12)','Oneonta (17)'])
    axs[1].set_ylim(2.5,-.5)
    fig.subplots_adjust(top=.74,left=.15,bottom=.19,right=.98,wspace=.43)
    fig.text(.03,.92,'ALMA   /   Which well had higher reported flow?',size=19,weight='bold')
    fig.text(.03,.85,'Pairwise ranking   •   50% is chance   •   49 producing wells across three New York surveys',size=12)
    axs[0].set_title('Astra inputs at Tug Hill',loc='left',weight='bold')
    axs[1].set_title('Regional comparisons',loc='left',weight='bold')
    for x,label,col in [(.6,'Astra audio','#2E3AE8'),(.73,'Local forest','#171818'),(.86,'Blend','#118370')]:
        fig.text(x,.095,label,color=col,weight='bold')
    fig.text(.03,.035,'Geo uses Landsat and geology. Local forests use additional regional well data. The same wells contribute to multiple pairs.',size=10,color='#565656')
    fig.savefig(OUT/'ranking.png',dpi=165)

def notebook():
    doc=nb.v4.new_notebook()
    md=nb.v4.new_markdown_cell
    code=nb.v4.new_code_cell
    doc.cells=[md("""# ALMA · Ranking nearby well flow from ground motion
This aggregate analysis runs offline. The [study design and data pipeline](../research/raw/README.md) explain how to reconstruct predictions and verify scores from source records. Scores compare unequal discharges within test groups. Each predicted tie earns half credit. All 49 wells reported flow."""),
    code("""from pathlib import Path
import json
import pandas as pd
from IPython.display import Image, display
root = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p/'results/groundwater/raw').is_dir())
folder = root/'results/groundwater/raw'
def read(name):
    return json.loads((folder/(name+'.json')).read_text())
study, local = read('summary'), read('local')
assert sum(r['n'] for r in study.values()) == 49
assert all(r['zeros']==0 for r in study.values())
display(Image(filename=str(folder/'ranking.png'), width=950))"""),
    md("""## How often would a random ranking do as well?
The random_ge column is the fraction of 20,000 within-block shuffles matching or beating the observed score, with a plus-one correction. This is a reference under exchangeability. Pair outcomes are dependent. The first table uses the original error-minimizing prompt."""),
    code("""display(pd.DataFrame(read('previous')).T)
for region, data in study.items():
    print(region, '·', data['n'], 'test wells ·', local[region]['training'], 'regional training records')
    combined = {**data['results'], **local[region]['results']}
    display(pd.DataFrame({k:v for k,v in combined.items() if not k.endswith(('_first','_reverse','_agreement'))}).T)"""),
    md("""## Sensitivity to presentation
First and reverse are separate API requests with remapped IDs. Agreement compares the two rankings. Model variability can also change answers."""),
    code("""rows=[]
for area, data in study.items():
    r=data['results']
    for key in r:
        if key+'_first' in r:
            rows.append([area,key]+[r[key+suffix]['concordance'] for suffix in ('_first','_reverse','_agreement','')])
display(pd.DataFrame(rows,columns=['Survey','Inputs','First','Reverse','Agreement','Mean rank score']))"""),
    md("""## Interpretation
Tug Hill is reused. Only audio was transferred directly with Astra to the two new areas. The regional forest also has access to local records. No comparison here tests finding new water or transferring these results to MENA.""")]
    NotebookClient(doc,kernel_name='python3',timeout=90).execute(cwd=str(ROOT))
    nb.write(doc,ROOT/'notebooks/08_raw_ground_motion.ipynb')

if __name__=='__main__':
    audit()
    plot()
    notebook()
