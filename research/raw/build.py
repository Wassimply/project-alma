import sys,re,zipfile,json
from pathlib import Path
from extra import C,match,np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fusion'))
from features import CACHE,cohort,blocks,matrices
from signals import spectrum
from scipy.io import wavfile
from pyproj import Transformer
import rasterio

OUT=C.parents[2]/'results/groundwater/raw'
OUT.mkdir(exist_ok=True,parents=True)

def trace(site,group):
    path={'tug':CACHE/'tug.zip','spring':C/'spring.zip'}.get(group,C/(site+'.zip'))
    with zipfile.ZipFile(path) as z:
        names=[f for f in z.namelist() if f.lower().endswith('.dat') and (group=='oneonta' or f.split('/')[-2]==site)]
        if len(names)!=1:raise ValueError(names)
        h,v=z.read(names[0]).split(b'[mm/s]',1)
        u,v=v.split(b'\n',1)
        assert re.search(rb'Sampling rate:\s+128 Hz',h) and re.search(rb'NS\s+EW\s+Z\s+',h) and u.count(b'[mm/s]')==2
        a=np.fromstring(v.decode('ascii'),sep=' ').reshape(-1,3+u.count(b'[g]'))[:,:3]
        if group!='tug':
            coords=re.findall(rb'(Latitude|Longitude):\s+(\d+).(\d+\.\d+)\s*([NW])',h)
            if len(coords)==2:
                lat,lon=[(int(d)+float(m)/60)*(1 if t==b'N' else -1) for _,d,m,t in coords]
                row=match(group).loc[site]
                if np.hypot((lat-row.latitude)*111000,(lon-row.longitude)*82000)>100:raise ValueError('GPS disagreement')
        hv,n=spectrum(a)
        x=a[len(a)//2-16000:len(a)//2+16000]
        assert x.shape==(32000,3) and np.all(x.std(0)>0)
        return np.rint(x*32767/np.abs(x).max()).astype('int16'),np.log(hv.reshape(8,8)).mean(1)

def weather(d):
    rain=[]
    for i in range(1,13):
        p=C/f'rain{i:02}.zip'
        with zipfile.ZipFile(p) as z: tif,=[s for s in z.namelist() if s.endswith('.tif')]
        with rasterio.open(f'zip://{p}!{tif}') as r:
            x,y=Transformer.from_crs(32618,r.crs,always_xy=True).transform(d.x,d.y)
            rain.append([a[0] for a in r.sample(zip(x,y))])
    q=np.array(rain,dtype=float).T
    assert np.all((q>=0)&(q<1000))
    return np.c_[q,np.lib.stride_tricks.sliding_window_view(q,3,axis=1).sum(2).min(1)]

def build():
    d=cohort()
    sites=list(d.index)
    waves={}
    for group,data in [('tug',d),('spring',match('spring')),('oneonta',match('oneonta'))]:
        for s in data.index:
            try:waves[s]=trace(s,group)
            except (ValueError,AssertionError) as e:
                if group=='tug':raise
                print('excluded',s,repr(e))
    assert len({v[0].tobytes() for v in waves.values()})==len(waves)
    np.savez(C/'hv.npz',**{k:v[1] for k,v in waves.items()})
    rain=weather(d)
    np.save(C/'rain.npy',rain)
    geo=matrices(d)['satellite']
    groups={k:([sites[i] for i in t],[sites[i] for i in q]) for k,(t,q) in blocks(d).items()}
    for k in ['spring','oneonta']:groups[k]=(sites,[s for s in match(k).index if s in waves])
    (C/'groups.json').write_text(json.dumps(groups))
    for k,(t,q) in groups.items():
        print(k,len(t),len(q))
        rng=np.random.default_rng(1729)
        t,q=list(rng.permutation(t)),list(rng.permutation(q))
        for rev in range(2):
            tag=k+str(rev)
            if rev:t.reverse();q.reverse()
            a=np.vstack([np.vstack([waves[s][0],np.zeros((4000,3),dtype='int16')]) for s in t+q])
            for i in range(3):wavfile.write(C/f'{tag}.{i}.wav',16000,a[:,i])
            (C/(tag+'.order')).write_text(json.dumps(q))
            for mode in (['raw'] if k in ('spring','oneonta') else ['raw','geo','geo_raw','geo_rain','geo_raw_rain']):
                rows=[]
                for j,s in enumerate(t+q):
                    row={'id':f'T{j:02}' if s in t else f'Q{j-len(t):02}'}
                    if s in t:row['gpm']=float(d.loc[s,'gpm'])
                    if 'geo' in mode:
                        i=sites.index(s)
                        row.update(unit=d.loc[s,'unit'],landsat=geo[i].round(5).tolist())
                    if 'rain' in mode:row['rain']=rain[i].round(1).tolist()
                    if 'raw' in mode:row['start']=j*2.25
                    rows.append(row)
                (C/f'{tag}_{mode}.json').write_text(json.dumps(rows))
if __name__=='__main__':build()
