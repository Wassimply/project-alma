"""Generate and execute the public Study 10 notebook with no network or private files."""

import json
import os
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

import nbformat as nb
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[2]
NAMES = ["19_study10_benchmark"]


def cells(idx):
    b = nb.v4.new_notebook(
        metadata={
            "kernelspec": {
                "name": "python3",
                "language": "python",
                "display_name": "Python 3",
            }
        }
    )

    def add(kind, s):
        cell = kind(dedent(s).strip())
        cell["id"] = f"study10-{len(b.cells):02d}"
        b.cells.append(cell)

    def md(s):
        add(nb.v4.new_markdown_cell, s)

    def code(s):
        add(nb.v4.new_code_cell, s)

    md("""
    # Study 10 · What should a groundwater survey team measure?
    Project ALMA · MENA and Africa · December 2026

    This offline notebook checks the published ranking, counts, paired changes and uncertainty.
    It uses the aggregate release. The [full pipeline](../research/study10/README.md) rebuilds the inputs from pinned public records, fits the models and verifies the API requests. This notebook makes no API calls.
    """)
    code("""
    from pathlib import Path
    from hashlib import sha256
    import json
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    from IPython.display import display

    root = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p/'research/study10/PROTOCOL.md').exists())
    def load(name):
        return json.loads((root/'results/groundwater/study10'/f'{name}.json').read_text())
    g,k,q,a = map(load,['ghana','kenya','monitoring','audit'])
    fingerprint = sha256((root/'research/study10/PROTOCOL.md').read_bytes()).hexdigest()
    assert all(record['protocol']==fingerprint for record in (g,k,q))
    t = g['transfer']
    print('Protocol',fingerprint)
    print(g['primary'],'linked Ghana profiles out of',g['table_rows'])
    """)
    md("""
    ## 1 · How well did the rankings travel between two districts?

    Compare the higher-flow well in each unequal pair. A scoring tie earns half a point.
    Models trained in one district see none of the other district’s labels during fitting.
    The simple electrical rule comes from the source thesis. Each district receives equal weight.
    """)
    code("""
    rule = []
    for (name,district),audit in zip(t['districts'].items(),a['integrity']['districts']):
        pairs=audit['correct']+audit['incorrect']+audit['tied']
        c=(audit['correct'] + .5*audit['tied'])/pairs
        rule.append(c)
        assert np.isclose(c,district['scores']['resistivity']['concordance'])
        print(name,district['n'],'wells,',pairs,'pairs,',f'{c:.1%}')
    assert np.isclose(np.mean(rule), t['macro']['resistivity'])
    labels={'resistivity':'Lower layer-3 resistivity','numeric':'Electrical regression',
            'combined':'Map + electrical regression','hybrid':'Electrical + AI ranks',
            'profile':'Astra on plots','landscape':'Astra on plots + terrain',
            'map':'Terrain and drainage','scrambled':'Map + shuffled electrical data'}
    keys=list(labels)
    point=np.array([t['macro'][key] for key in keys])*100
    lo,hi=np.array([t['site_intervals'][key] for key in keys]).T*100
    fig,ax=plt.subplots(figsize=(8,4))
    ax.errorbar(point,range(len(keys)),xerr=[point-lo,hi-point],fmt='o',color='#2E3AE8',capsize=3)
    ax.axvline(50,ls='--',color='#737474')
    ax.set(yticks=range(len(keys)),yticklabels=labels.values(),xlim=(0,100),xlabel='Correct pair ranking (%) · 95% site intervals')
    ax.invert_yaxis()
    ax.spines[['right','top']].set_visible(False)
    plt.tight_layout()
    from io import BytesIO
    from IPython.display import Image
    image=BytesIO()
    fig.savefig(image,format="png",dpi=135,bbox_inches="tight")
    plt.close(fig)
    display(Image(data=image.getvalue()))
    """)
    md("""
    Intervals resample the wells within each district, keeping fitted scores fixed. The 541 pairs share wells. The two districts cannot represent the diversity of new regions. All 33 third-layer values in Garu also appear in a drill-log table, so the timing of the interpretation remains uncertain.
    """)
    code("""
    # Check paired differences with their own intervals. Do not subtract marginal intervals.
    for key in ['combined_minus_map','hybrid_minus_numeric']:
        v=t['contrasts'][key]
        left,right=key.split('_minus_')
        assert np.isclose(v['delta'],t['macro'][left]-t['macro'][right])
        print(key,round(v['delta']*100,1),'points',np.round(np.array(v['interval'])*100,1))
    for mode in ('profile','landscape'):
        receipt=load('astra_'+mode)
        assert fingerprint==receipt['design'] and len(receipt['rows'])==g['primary']
        assert receipt['usage']['calls']==len({r['request'] for r in receipt['rows']})
        print(mode,receipt['usage']['calls'],'unique requests')
    """)
    md("""
    ## 2 · Keep the number of picks fixed while changing the required flow

    A team picks eight in Garu Tempane and four in Bawku West. The airlift test gives initial flow at already producing boreholes. It cannot establish sustained yield, dry-hole risk or water quality.
    """)
    code("""
    def shortlist(key,threshold):
        out=[d['scores'][key]['cutoffs_lpm'][threshold] for d in t['districts'].values()]
        return sum(r['hits'] for r in out),sum(r['expected_hits'] for r in out)
    table={}
    for cutoff,name in [('1m3h','1 m³/h'),('60','60 L/min'),('120','120 L/min')]:
        table[name]={labels[key]:shortlist(key,cutoff)[0] for key in keys}
        table[name]['Random expectation']=shortlist('map',cutoff)[1]
    display(pd.DataFrame(table).round(2))
    print('Observed extra hits per surveyed site over the map at 60 L/min',
          round((shortlist('resistivity','60')[0]-shortlist('map','60')[0])/g['primary'],3))
    """)
    md("""
    This last number is an optimistic break-even fraction of the value of an additional qualifying site. It assumes equal drilling budgets and a fixed set of candidates. A repeat on independent sites and actual survey prices are needed before any spending decision.
    ## 3 · Does more map context improve selection in Turkana?
    """)
    code("""
    s=k['spatial']
    print(k['inventory'])
    print(k['cross_county'])
    print('Reported positive picks out of',s['slots'])
    display(pd.Series(s['hits']).to_frame('picks'))
    diff=s['hits']['expanded']-s['hits']['terrain']
    assert np.isclose(100*diff/s['slots'],s['delta_per_100'])
    print('Gain per 100 slots',round(100*diff/s['slots'],1),'cell interval',s['interval_per_100'])
    print('Including unknowns',s['all_candidates'])
    for area,data in k['exploratory_no_depth']['areas'].items():
        print('Relaxed depth rule',area,data['hits']['expanded'],'vs',data['hits']['terrain'],'of',data['slots'])
    """)
    md("""
    The main inventory has just four explicit dry holes. The missing outcomes can reverse the result. The revised two-county population drops the positive-depth requirement only as a sensitivity check.
    ## 4 · Monitoring conductivity at existing wells
    """)
    code("""
    rows=[]
    for key in ['lodwar','lodwar_depth_check','mosul']:
        data=q[key]
        err=[data[m]['mae'] for m in ['others','previous']]
        assert np.isclose(err[0]-err[1],data['mean_saving'])
        rows.append([key,data['sites'],data['visits'],*err,*data['site_interval']])
    display(pd.DataFrame(rows,columns=['study','sites','visits','other sites','prior reading','saving low','saving high']).round(1))
    print('Turkana schedule audit',a['turkana']['scheduled'],'proposed,',a['turkana']['scored'],'scored')
    """)
    md("""
    Errors are mean absolute errors in µS/cm. Mosul has only eight distinct wells and its interval for the saving includes zero. A conductivity reading cannot certify safe drinking water.

    ## What to test next

    Freeze raw electrical curves and the hydrogeologist’s interpretation before drilling. Track all attempts, relocations and failed holes. Score water encounter, sustained flow, conductivity and cost separately against a fixed expert shortlist. See the [decision record](../research/study10/FIELD.md).
    """)
    return b


def generate():
    root = ROOT / "data/cache/study10"
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        p = Path(tmp) / "kernels/python3"
        p.mkdir(parents=True)
        (p / "kernel.json").write_text(
            json.dumps(
                {
                    "argv": [
                        sys.executable,
                        "-m",
                        "ipykernel_launcher",
                        "-f",
                        "{connection_file}",
                    ],
                    "display_name": "Python 3",
                    "language": "python",
                }
            )
        )
        os.environ.update(
            JUPYTER_PATH=tmp,
            JUPYTER_RUNTIME_DIR=tmp,
            IPYTHONDIR=tmp,
            MPLCONFIGDIR=tmp,
            PYTHONHASHSEED="0",
            MPLBACKEND="Agg",
        )
        # Build the font cache before launching the first kernel so the
        # one-time Matplotlib progress notice stays outside this notebook.
        from matplotlib import font_manager

        font_manager.findfont("DejaVu Sans")
        for idx, name in enumerate(NAMES, 19):
            b = cells(idx)
            NotebookClient(
                b,
                timeout=90,
                kernel_name="python3",
                record_timing=False,
                resources={"metadata": {"path": str(ROOT / "notebooks")}},
            ).execute()
            b.metadata["language_info"] = {
                "name": "python",
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "pygments_lexer": "ipython3",
            }
            nb.validate(b)
            assert any(
                "image/png" in o.get("data", {})
                for c in b.cells
                for o in c.get("outputs", [])
            )
            assert all(
                "error" != o.output_type for c in b.cells for o in c.get("outputs", [])
            )
            nb.write(b, ROOT / "notebooks" / (name + ".ipynb"))
            print(name, len(b.cells), "cells executed", flush=True)


if __name__ == "__main__":
    generate()
