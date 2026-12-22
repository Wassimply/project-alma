"""Score pre-specified models. This file never invokes a paid service."""
import hashlib
import json
import re
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor

from features import cohort, blocks, separated, matrices, CACHE, F
from packet import packet
from signals import OUT

MODES = ('satellite','satellite_geology','vibration','fusion')


def metric(y,p):
    y,p = np.array(y),np.array(p)
    if not np.all(np.isfinite(p)) or np.any(p<0) or len(p)!=len(y):
        raise ValueError('bad forecast')
    rank = spearmanr(y,p).statistic if np.ptp(y) and np.ptp(p) else None
    return {'log_mae':round(float(abs(np.log1p(y)-np.log1p(p)).mean()),4),
            'median_abs_gpm':round(float(np.median(abs(y-p))),3),
            'spearman':None if rank is None else round(float(rank),3)}


def local(d, splits):
    features = matrices(d)
    preds = {name:np.full(len(d),np.nan) for name in ['median',*features]}
    for train,test in splits:
        labels = np.log1p(d.gpm.to_numpy()[train])
        preds['median'][test] = np.expm1(np.median(labels))
        for k,x in features.items():
            model = RandomForestRegressor(n_estimators=160,min_samples_leaf=2,
                max_features=1.,random_state=417)
            model.fit(x[train],labels)
            preds[k][test] = np.expm1(model.predict(x[test]))
    return preds


def read_response(name):
    r = json.loads((OUT/f'{name}.json').read_text())
    if not r['model'].startswith('gpt-6.3-astra'):
        raise ValueError('unexpected model')
    for k,suffix in [('packet','json'),('image','png')]:
        digest = hashlib.sha256((CACHE/(r['fold']+'.'+suffix)).read_bytes()).hexdigest()
        if r[k+'_sha256']!=digest:
            raise ValueError('Input hash mismatch: '+name+' '+k)
    return r


def astra(d,splits):
    p = {'astra_'+m:np.full(len(d),np.nan) for m in MODES}
    repeated = []
    controls = [np.full(len(d),np.nan) for _ in range(3)]
    usage = dict(input_tokens=0,output_tokens=0,requests=0)
    for name,(train,test) in splits.items():
        for mode in MODES:
            stem = name if mode=='fusion' else name+'_'+mode
            _,data,ids = packet(d,train,test,mode)
            if json.loads((CACHE/(stem+'.json')).read_text())!=data:
                raise ValueError('cohort or order changed')
            for run in ([stem,stem+'2',stem+'3'] if stem=='north' else [stem]):
                record = read_response(run)
                if record['fold']!=stem:
                    raise ValueError('Wrong response fold')
                usage['requests']+=1
                for key in ['input_tokens','output_tokens']:
                    usage[key]+=record['usage'][key]
                forecast = [record['predictions'][f'Q{i+1:02d}'] for i in range(len(ids))]
                if stem=='north':
                    repeated.append(forecast)
                if run==stem:
                    p['astra_'+mode][ids] = forecast
        for j in range(3):
            run = f'{name}_shift{j+1}'
            record = read_response(run)
            _,data,ids = packet(d,train,test,shift=j+1)
            if record['fold']!=run or json.loads((CACHE/(run+'.json')).read_text())!=data:
                raise ValueError('invalid rotated control')
            usage['requests']+=1
            for key in ['input_tokens','output_tokens']:
                usage[key]+=record['usage'][key]
            controls[j][ids] = [record['predictions'][f'Q{i+1:02d}'] for i in range(len(ids))]
    repeated = np.asarray(repeated)
    _,_,order = packet(d,*splits['north'])
    repeat = {'scores':[metric(d.gpm.to_numpy()[order],q) for q in repeated],
              'median_prediction_range_gpm':float(np.median(np.ptp(repeated,axis=0)))}
    return p,repeat,usage,controls


def seismic_check():
    df = pd.read_csv(CACHE/'tug.csv',encoding='cp1252',skiprows=2,nrows=139)
    picks = df.iloc[:,9].str.extract(r'^~?([0-9.]+)',expand=False).astype(float).to_numpy()
    with np.load(CACHE/'spectra.npz') as z:
        curves = np.stack([z[k][1:] for k in df.iloc[:,1]])
        windows = int(sum(z[k][0] for k in z.files))
    auto = F[curves.argmax(axis=1)]
    mask = (picks>=F[0]) & (picks<=F[-1])
    flags = json.loads((CACHE/'audit.json').read_text())
    clean = mask & np.array([not flags[k] for k in df.iloc[:,1]])
    return {'clean_in_band':int(clean.sum()),
            'clean_within_20pct':int((abs(auto[clean]/picks[clean]-1)<=.2).sum()),
            'clean_rank_correlation':round(float(spearmanr(auto[clean],picks[clean]).statistic),3),
            'recordings':len(df),'windows':windows,'in_band':int(mask.sum()),
            'peaks_within_20pct':int((abs(auto[mask]/picks[mask]-1)<=.2).sum()),
            'rank_correlation':round(float(spearmanr(auto[mask],picks[mask]).statistic),3)}


def compare(d,p,idx):
    actual = d.gpm.to_numpy()[idx]
    pred = {k:v[idx] for k,v in p.items()}
    summary = {k:metric(actual,v) for k,v in pred.items()}
    gains = {}
    for prefix in ('','astra_'):
        if prefix+'fusion' not in summary:
            continue
        err = lambda name: abs(np.log1p(actual)-np.log1p(pred[prefix+name]))
        diff = err('satellite_geology')-err('fusion')
        gains[prefix+'fusion'] = dict(log_mae_reduction=round(float(diff.mean()),4),
            better=int((diff>1e-10).sum()),worse=int((diff < -1e-10).sum()))
    return {'n':len(idx),'scores':summary,'vibration_added':gains}


def ranking(y,p,splits):
    # Compare only sites scored by the same fitted model. Equal observed yields
    # are uninformative. Equal predictions receive half credit.
    totals = {k:0. for k in p}
    pairs = 0
    for _,test in splits.values():
        i,j = np.triu_indices(len(test),1)
        a,b = test[i],test[j]
        diff = y[a]-y[b]
        pairs += int(np.count_nonzero(diff))
        for k,forecast in p.items():
            predicted = forecast[a]-forecast[b]
            totals[k]+=int((diff*predicted>0).sum())+.5*int(((diff!=0)&(predicted==0)).sum())
    return {'unequal_pairs':pairs,'concordance':{k:round(v/pairs,4) for k,v in totals.items()}}


def evaluate():
    d = cohort()
    splits = blocks(d)
    out = {'signal_check':seismic_check(), 'matches_m':np.percentile(d.distance,[0,50,100]).round(1).tolist(),
           'reported_zero_gpm':int((d.gpm==0).sum())}
    p = local(d,splits.values())
    extra,out['repeat_north'],out['usage'],controls = astra(d,splits)
    p.update(extra)
    out['within_block'] = ranking(d.gpm.to_numpy(),p,splits)
    top = int(np.argmax(d.gpm.to_numpy()))
    out['highest_flow'] = {'observed':float(d.iloc[top].gpm),
                           'astra':float(p['astra_fusion'][top]),'forest':round(float(p['fusion'][top]),2)}
    out['rotations'] = [metric(d.gpm.to_numpy(),q) for q in controls]
    for k,(train,test) in splits.items():
        out[k] = dict(train=len(train),**compare(d,p,test))
    out['pooled'] = compare(d,p,np.arange(len(d)))
    out['sensitivity'] = {}
    for radius in [100,250,500]:
        sample = cohort(radius)
        alone = local(sample,(separated(sample,[i]) for i in range(len(sample))))
        out['sensitivity'][str(radius)] = compare(sample,alone,np.arange(len(sample)))
    # Row-level outcomes and exact inputs stay local.
    pd.DataFrame({'gpm':d.gpm,**p}).to_csv(CACHE/'predictions.csv')
    (OUT/'summary.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    return out


if __name__=='__main__':
    scores = evaluate()
    print('signal',scores['signal_check'])
    print('north, pooled, sensitivity')
    for r in [scores['north'],scores['pooled'],*scores['sensitivity'].values()]:
        print(r['n'],{k:m['log_mae'] for k,m in r['scores'].items()})
