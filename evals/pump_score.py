"""MIMII pair decisions. Do not combine these counts with synthetic controls."""
from pathlib import Path
import json
import argparse

ROOT = Path(__file__).resolve().parents[1]

def pump_scores(run='baseline'):
    folder=ROOT/'results/pumps'/run
    source=json.loads((ROOT/'evals/mimii/manifest.json').read_text())['samples']
    rows=[]
    for i in range(1,13):
        key=f'P{i:02d}'
        pred=json.loads((folder/(key+'.json')).read_text())
        left,right=[source[pred[k]]['member'].split('/') for k in ('a','b')]
        assert pred['id']==key and left[1]==right[1]
        labels=[m[2] for m in [left,right]]
        assert labels.count('abnormal')<=1 and set(labels)<=set(['normal','abnormal'])
        expected='neither' if 'abnormal' not in labels else 'AB'[labels.index('abnormal')]
        observed=pred['answer']['clip']
        assert observed in ('A','B','neither','uncertain')
        rows.append(dict(case=key,pump=left[1][-2:],expected=expected,observed=observed,
                         passed=expected==observed))
    anomalies=[r for r in rows if r['expected']!='neither']
    controls=[r for r in rows if r['expected']=='neither']
    assert len(controls)==4 and len(anomalies)==8
    assert [r['expected'] for r in rows]==['B','A','neither']*4
    return dict(paired_correct=sum(r['passed'] for r in anomalies),
        both_orders_correct=sum(rows[i]['passed'] and rows[i+1]['passed'] for i in range(0,12,3)),
        controls_correct=sum(r['passed'] for r in controls),
        control_false_alarms=sum(r['observed'] in ('A','B') for r in controls),
        uncertain=sum(r['observed']=='uncertain' for r in rows),rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',default='baseline')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    out=pump_scores(args.run)
    path=ROOT/'results/pumps'/args.run/'scores.json'
    if args.write:
        path.write_text(json.dumps(out,indent=2)+'\n')
    elif path.exists() and json.loads(path.read_text())!=out:
        raise ValueError('Pump results changed')
    print({k:v for k,v in out.items() if k!='rows'})
    for r in out['rows']:
        print(r['case'],r['pump'],r['expected'],r['observed'])
