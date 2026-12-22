"""Exploratory regional controls, with every evaluation station buffered."""
from build import C,CACHE,OUT,cohort,match,weather,np,json,Transformer
from score import compare,rankdata
from fetch import get
from sources import shapefile,rasterize,from_origin,cdist,pd
from sklearn.ensemble import RandomForestRegressor

def units(x,y):
    left,top=x.min()-100,y.max()+100
    labels=['']
    shapes=[]
    for sheet in ('Niagara','HudsonMohawk','FingerLakes','Adirondack'):
        p=CACHE/(sheet+'.zip')
        if not p.exists():p=get(sheet+'.zip',f'https://nysm.nysed.gov/sites/default/files/{sheet}_Surficial_0.zip')
        with shapefile.Reader(str(p)) as src:
            for row in src.iterShapeRecords(bbox=(left,y.min()-100,x.max()+100,top)):
                m=row.record.MATERIAL.strip()
                if m not in labels:labels.append(m)
                shapes.append((row.shape.__geo_interface__,labels.index(m)))
    shape=int((top-y.min())/30)+2,int((x.max()-left)/30)+2
    grid=rasterize(shapes,out_shape=shape,transform=from_origin(left,top,30,30),dtype='uint8')
    return np.array(labels)[grid[((top-y)/30).astype(int),((x-left)/30).astype(int)]]

def local(k):
    d=cohort() if k=='tug' else match(k)
    w=pd.read_csv(CACHE/'ny.csv' if k=='tug' else C/(k+'-wells.csv')).rename(columns={'yield_test_average_discharge':'gpm'})
    w=w[w.gpm.ge(0)].drop_duplicates('dec_well_number',keep=False)
    tr=Transformer.from_crs(4326,32618,always_xy=True)
    for a in (d,w):
        if 'x' not in a:a['x'],a['y']=tr.transform(a.longitude,a.latitude)
    def dist():return cdist(d[['x','y']],w[['x','y']])
    w=w[dist().min(0)>1250]
    assert dist().min()>1250
    n=len(w)
    a=pd.concat([w[['x','y']],d[['x','y']]])
    m=units(a.x.to_numpy(),a.y.to_numpy())
    rainfall=weather(a)
    y=np.log1p(w.gpm.to_numpy())
    pred=pd.DataFrame(index=d.index)
    pred['neighbors']=y[dist().argsort(axis=1)[:,:20]].mean(1)
    pred['material']=[y[m[:n]==v].mean() if v in m[:n] else y.mean() for v in m[n:]]
    base=np.c_[a.x,a.y,pd.get_dummies(m).to_numpy(dtype=float)]
    for key,x in [('mapped',base),('mapped_rain',np.c_[base,rainfall])]:
        rf=RandomForestRegressor(n_estimators=300,min_samples_leaf=12,random_state=72,n_jobs=3)
        pred[key]=rf.fit(x[:n],y).predict(x[n:])
    print(k,n,'training wells, missing material',sum(m[n:]==''),flush=True)
    return d,pred,n

def run():
    result={}
    groups=json.loads((C/'groups.json').read_text())
    for k,folds in [('tug',['north','middle','south']),('spring',['spring']),('oneonta',['oneonta'])]:
        d,p,n=local(k)
        parts={}
        for f in folds:
            test=groups[f][1]
            y=d.loc[test,'gpm'].values
            for col in p:
                parts.setdefault(col,[]).append((y,p.loc[test,col].values))
            ranks=[]
            for rev in range(2):
                tag=f+str(rev)
                path=OUT/(tag+'_raw.json')
                if not path.exists():continue
                scores=json.loads(path.read_text())['predictions']
                order=json.loads((C/(tag+'.order')).read_text())
                ranks.append(rankdata([scores[f'Q{order.index(s):02}'] for s in test]))
            if len(ranks)==2:
                combined=rankdata(p.loc[test,'mapped_rain'].values)+np.mean(ranks,axis=0)
                parts.setdefault('blend',[]).append((y,combined))
        result[k]=dict(training=n,results={key:compare(v) for key,v in parts.items() if len(v)==len(folds)})
        print({a:b['concordance'] for a,b in result[k]['results'].items()})
    if all('blend' in v['results'] for v in result.values()):
        (OUT/'local.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run()
