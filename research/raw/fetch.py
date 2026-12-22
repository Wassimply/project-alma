"""Fetch public survey archives and monthly historical precipitation; no well IDs leave the cache."""
import hashlib, json, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
C=Path(__file__).resolve().parents[2]/'data/cache/raw'
C.mkdir(parents=True,exist_ok=True)
def get(name,url,checksum=None):
    p=C/name
    if not p.exists():
        t=p.with_suffix(p.suffix+'.part')
        subprocess.run(['curl','-fsSL','--retry','2','--max-time','480',url,'-o',str(t)],check=True)
        t.replace(p)
    if checksum:
        with p.open('rb') as f:assert hashlib.file_digest(f,'md5').hexdigest()==checksum
    if p.suffix=='.zip':assert zipfile.is_zipfile(p)
    return p

def jobs():
    for id,short,bbox in [('P92NSO7T','oneonta',(42.1,42.7,-75.6,-74.6)),('P9IJEDA2','spring',(42.35,42.7,-78.95,-78.2))]:
        item=json.loads(get(id+'.json','https://api.datacite.org/dois/10.5066/'+id).read_text())['data']['attributes']['url']
        fs=json.loads(get(id+'-sb.json',item+'?format=json').read_text())['files']
        for f in fs:
            if f['name'].endswith('.csv') or (short=='spring' and f['name'].endswith('.zip')):
                yield short+Path(f['name']).suffix,f['url'],f['checksum']['value']
        s,n,w,e=bbox
        yield short+'-wells.csv','https://data.ny.gov/resource/6gke-uhe4.csv?'+urlencode({'$select':'dec_well_number,latitude,longitude,yield_test_average_discharge','$where':f'latitude between {s} and {n} and longitude between {w} and {e}','$limit':50000})
    for i in range(1,13):
        yield f'rain{i:02}.zip',f'https://services.nacse.org/prism/data/get/us/4km/ppt/1999{i:02}'

if __name__=='__main__':
    with ThreadPoolExecutor(5) as pool:
        tasks=[pool.submit(get,*j) for j in jobs()]
        for task in tasks: print(task.result().name,flush=True)
