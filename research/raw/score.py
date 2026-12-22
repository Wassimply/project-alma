from build import C,OUT,cohort,matrices,match,json,np
from scipy.stats import rankdata
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def compare(parts):
    rng=np.random.default_rng(72)
    null=np.zeros(20000)
    total=hits=0
    for y,p in parts:
        i,j=np.triu_indices(len(y),1)
        keep=y[i]!=y[j]
        i,j=i[keep],j[keep]
        total+=len(i)
        def count(x):
            return ((1+np.sign(y[i]-y[j])*np.sign(x[...,i]-x[...,j]))/2).sum(axis=-1)
        hits+=count(p)
        null+=count(rng.permuted(np.tile(p,(len(null),1)),axis=1))
    return dict(pairs=total,credit=float(hits),concordance=round(float(hits/total),4),
                random_ge=round(float((1+(null>=hits).sum())/(1+len(null))),4))

def score():
    groups=json.loads((C/'groups.json').read_text())
    d=cohort()
    y=d.gpm.to_dict()
    for n in ['spring','oneonta']:y.update(match(n).gpm.to_dict())
    hv=dict(np.load(C/'hv.npz'))
    geo=matrices(d)['satellite_geology']
    rain=np.load(C/'rain.npy')
    summary={}
    for region,folds in [('tug',['north','middle','south']),('spring',['spring']),('oneonta',['oneonta'])]:
        preds={}
        for f in folds:
            train,test=groups[f]
            assert not set(train)&set(test)
            truth=np.array([y[s] for s in test])
            def add(k,v):preds.setdefault(k,[]).append((truth,v))
            X=np.array([hv[s] for s in train+test])
            xs={'hv':X}
            if region=='tug':
                idx=d.index.get_indexer(train+test)
                xs.update(geo=geo[idx],geo_hv=np.c_[geo[idx],X],geo_hv_rain=np.c_[geo[idx],X,rain[idx]])
            for mode,x in xs.items():
                n=len(train)
                model=make_pipeline(StandardScaler(),Ridge(alpha=10))
                model.fit(x[:n],np.log1p([y[s] for s in train]))
                add('ridge_'+mode,model.predict(x[n:]))
            for mode in ['raw','geo','geo_rain','geo_raw','geo_raw_rain']:
                ranks=[]
                for rev in range(2):
                    tag=f+str(rev)
                    path=OUT/f'{tag}_{mode}.json'
                    if not path.exists():continue
                    a=json.loads(path.read_text())['predictions']
                    order=json.loads((C/(tag+'.order')).read_text())
                    assert sorted(order)==sorted(test) and len(a)==len(test)
                    ranks.append(rankdata([a[f'Q{order.index(s):02}'] for s in test]))
                if len(ranks)==2:
                    add(mode,np.mean(ranks,axis=0))
                    add(mode+'_first',ranks[0]);add(mode+'_reverse',ranks[1])
                    preds.setdefault(mode+'_agreement',[]).append(tuple(ranks))
        results={k:compare(parts) for k,parts in preds.items() if len(parts)==len(folds)}
        q=[s for f in folds for s in groups[f][1]]
        summary[region]=dict(n=len(q),zeros=sum(int(y[s]==0) for s in q),results=results)
        print(region,len(q),summary[region]['zeros'],{k:(v['concordance'],v['random_ge']) for k,v in results.items() if not k.endswith(('first','reverse','agreement'))})
    if all('raw' in a['results'] for a in summary.values()) and len(summary['tug']['results'])==24:
        (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':score()
