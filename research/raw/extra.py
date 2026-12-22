from fetch import C,get,json,ThreadPoolExecutor
import pandas as pd
from pyproj import Transformer
from scipy.spatial.distance import cdist
import numpy as np

def match(name):
    a=pd.read_csv(C/(name+'.csv'),skiprows=1,encoding='latin1')
    a.columns=a.columns.str.lower()
    a=a.set_index('site_nm' if name=='spring' else 'hvsr_id')
    b=pd.read_csv(C/(name+'-wells.csv')).rename(columns={'yield_test_average_discharge':'gpm'})
    b=b[b.gpm.ge(0)].drop_duplicates('dec_well_number',keep=False).reset_index(drop=True)
    tr=Transformer.from_crs(4326,32617 if name=='spring' else 32618,always_xy=True)
    def pos(d):return np.array(tr.transform(d.longitude,d.latitude)).T
    r=cdist(pos(a),pos(b))
    a['distance']=r.min(axis=1)
    a['w']=r.argmin(axis=1)
    a['gpm']=b.gpm.values[a.w]
    return a[a.distance<=250].sort_values('distance').drop_duplicates('w')

if __name__=='__main__':
    for n in ['spring','oneonta']:
        d=match(n)
        print(n,len(d),list(d.index),flush=True)
    fs=json.loads((C/'P92NSO7T-sb.json').read_text())['files']
    with ThreadPoolExecutor(4) as p:
        for t in [p.submit(get,f['name'],f['url'],f['checksum']['value']) for f in fs if f['name'] in {x+'.zip' for x in d.index}]:print(t.result().name)
