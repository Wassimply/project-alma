"""Score cached predictions. All fields in a case must pass. Standard library only."""
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TOLERANCE={'et_mm':0.01,'change_pct':0.1,'baseline_m3':0.1}

def match(k, observed, expected):
    if expected is None or type(expected) is bool:
        return observed is expected
    if k in TOLERANCE:
        return type(observed) in (int,float) and abs(observed-expected)<=TOLERANCE[k]+1e-10
    if k in ('stress','above_capacity'):
        return isinstance(observed,list) and sorted(observed)==sorted(expected)
    return observed==expected

def score(run='baseline'):
    cases=json.loads((ROOT/'evals/cases.json').read_text())
    gold=json.loads((ROOT/'evals/gold.json').read_text())
    assert len(cases)==len(set(c['id'] for c in cases))==len(gold)
    rows=[]
    for c in cases:
        key=c['id']
        pred=json.loads((ROOT/'results'/run/(key+'.json')).read_text())
        if pred['id']!=key or not pred['model'].startswith('gpt-6.3-astra'):
            raise ValueError(f'Unexpected prediction {key}')
        expected=gold[key]['expected']
        observed=pred['answer']
        if set(observed)!=set(expected):
            raise ValueError(f'Missing or extra answers for {key}')
        failures=[k for k,v in expected.items() if not match(k,observed[k],v)]
        rows.append(dict(id=key,kind=c['kind'],condition=gold[key]['condition'],
                         fields=len(expected),failed=failures,passed=not failures,
                         expected=expected,observed=observed))
    return rows

def summary(rows):
    return {kind:dict(passed=sum(r['passed'] for r in rows if r['kind']==kind),
                      cases=sum(r['kind']==kind for r in rows))
            for kind in ('records','chart','audio')}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',default='baseline')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    rows=score(args.run)
    out=dict(summary=summary(rows),rows=rows)
    print(json.dumps(out['summary'],indent=2))
    for r in rows:
        for k in r['failed']:
            print(r['id'],k,'expected',r['expected'][k],'observed',r['observed'][k])
    path=ROOT/'results'/args.run/'scores.json'
    if args.write:
        path.write_text(json.dumps(out,indent=2)+'\n')
    elif path.exists() and json.loads(path.read_text())!=out:
        raise ValueError('Score file is stale. Review the raw predictions before updating it.')
