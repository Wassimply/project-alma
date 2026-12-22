"""Generate the aggregate plot from saved scores. No network or credentials."""
import json
import numpy as np
import matplotlib
if __name__=='__main__':
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from signals import OUT


def figure(s):
    fig, ax = plt.subplots(figsize=(10,5.65))
    fig.subplots_adjust(left=.25,right=.942,top=.705,bottom=.25)
    blue,ink,muted,rule = '#2E3AE8','#171818','#55595f','#e2e4ea'
    fig.text(.05,.92,'PROJECT ALMA    /    TUG HILL, NEW YORK                                      FIELD DATA     01',family='monospace',fontsize=11,color=blue)
    fig.text(.05,.823,'How much did ground vibrations help?',fontsize=23,fontweight='bold',color=ink)
    fig.text(.05,.766,f"{s['pooled']['n']} nearby well tests   ·   Three geographic holdouts   ·   Lower error is better",color=muted,fontsize=12)
    scores=s['pooled']['scores']
    keys=['satellite','vibration','satellite_geology','fusion']
    y=np.arange(4)[::-1]
    base=scores['median']['log_mae']
    ax.axvline(base,lw=1.4,color='#848689',ls='--')
    for yi in y:
        ax.axhline(yi,color=rule,lw=.7,zorder=0)
    for key,c,off in [('astra_',blue,.13),('',ink,-.13)]:
        vals=[scores[key+k]['log_mae'] for k in keys]
        ax.scatter(vals,y+off,c=c,s=60,zorder=3)
        for xi,yi in zip(vals,y+off):
            ax.annotate(f'{xi:.3f}',(xi,yi),xytext=(9,0),textcoords='offset points',va='center',fontsize=10,color=c,bbox=dict(facecolor='white',edgecolor='none',pad=.45))
    ax.set_yticks(y,['Satellite','Vibrations','Satellite + geology','All three inputs'],fontsize=11)
    ax.set_ylim(-.52,3.55)
    ax.margins(x=.14)
    ax.tick_params(axis='both',length=0,pad=10,labelcolor=muted)
    ax.spines[:].set_visible(False)
    handles=[Line2D([0],[0],color=c,marker='o',ls='None',label=label) for c,label in [(blue,'GPT-6.3 Astra'),(ink,'Random forest')]]
    handles.append(Line2D([0],[0],color='#848689',ls='--',label=f'Training median ({base:.4f})'))
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.039,.085),ncol=3,frameon=False,fontsize=11)
    fig.text(.05,.052,'Mean absolute error in ln(1 + gallons per minute). All matched wells produced water. Dry holes were untested.',color=muted,fontsize=10)
    return fig


if __name__=='__main__':
    fig=figure(json.loads((OUT/'summary.json').read_text()))
    fig.savefig(OUT/'comparison.png',dpi=160)
