"""Public inputs only. All coordinates, row-level matches and imagery stay in data/cache."""
import json
import re
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio
import requests
import shapefile
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.windows import Window
from scipy.spatial.distance import cdist

from signals import CACHE, extract

SCENE = 'LT05_L2SP_015030_19990517_02_T1'
PC = 'https://planetarycomputer.microsoft.com/api/'
SHEETS = ('Adirondack','FingerLakes')
BANDS = ('red','green','nir08','swir16','qa_pixel','qa_radsat')
UTM = Transformer.from_crs(4326, 32618, always_xy=True)
NY = 'https://data.ny.gov/resource/6gke-uhe4.csv'
QUERY = {'$select':'dec_well_number,latitude,longitude,yield_test_average_discharge,depth_to_bedrock_feet_bgs,depth_to_groundwater_feet,well_depth_feet_bgs',
         '$where':'latitude between 43.2 and 44.1 and longitude between -76.6 and -75.6','$limit':50000}


def fetch(url, name, params=None):
    target = CACHE/name
    if not target.exists():
        part = target.with_suffix('.part.'+target.suffix[1:])
        with requests.get(url,params=params,stream=True,timeout=90) as response:
            response.raise_for_status()
            with part.open('wb') as stream:
                for block in response.iter_content(1024**2):
                    stream.write(block)
        part.replace(target)


def download():
    CACHE.mkdir(parents=True,exist_ok=True)
    fetch('https://www.sciencebase.gov/catalog/item/5e4c2ba3e4b0ff554f6c6654?format=json','sb.json')
    for f in json.loads((CACHE/'sb.json').read_text())['files']:
        if f['name'].endswith(('.csv','.zip')):
            fetch(f['url'],'tug.'+f['name'].split('.')[-1])
    fetch(NY,'ny.csv',QUERY)
    fetch('https://data.ny.gov/api/views/6gke-uhe4.json','wellsmeta.json')
    for sheet in SHEETS:
        fetch(f'https://nysm.nysed.gov/sites/default/files/{sheet}_Surficial_0.zip',sheet+'.zip')
    extract()


def stations():
    df = pd.read_csv(CACHE/'tug.csv',encoding='cp1252',skiprows=2,nrows=139,dtype=str)
    df.index = df['HVSR site name']
    # Site numbers encode DMS. Exclude disagreements over .001 degree on either axis.
    def angle(value):
        return np.dot([float(a) for a in re.findall(r'[\d.]+',value)], [1,1/60,1/3600])
    lat,lon = df.Latitude.map(angle),df.Longitude.map(angle)
    ids = df['HVSR site number']
    err = np.maximum(abs(lat-ids.map(lambda a:angle(f'{a[:2]} {a[2:4]} {a[4:6]}'))),
                     abs(lon-ids.map(lambda a:angle(f'{a[6:9]} {a[9:11]} {a[11:13]}'))))
    df['x'],df['y'] = UTM.transform(-lon,lat)
    return df[err<=.001].copy()


def match(sites, radius=250):
    wells = pd.read_csv(CACHE/'ny.csv',dtype={'dec_well_number':str})
    assert len(wells)<50000 and wells.dec_well_number.is_unique
    wells = wells.rename(columns={'yield_test_average_discharge':'gpm'})
    wells = wells[wells.gpm.ge(0) & wells.gpm.notna()].copy()
    wells['wx'],wells['wy'] = UTM.transform(wells.longitude,wells.latitude)
    dist = cdist(sites[['x','y']],wells[['wx','wy']])
    paired = wells.iloc[dist.argmin(axis=1)][['wx','wy','dec_well_number','gpm']].copy()
    paired.index = sites.index
    paired['distance'] = dist.min(axis=1)
    paired = paired[paired.distance<=radius].sort_values('distance').drop_duplicates('dec_well_number')
    return sites.join(paired,how='inner').sort_values('y')


def geology(df):
    # Rasterize the two adjoining NYSM sheets locally on a 10 m grid.
    # Cell spacing is computational only, not the accuracy of the 1:250,000 map.
    left,top = df.x.min()-50,df.y.max()+50
    trans = from_origin(left,top,10,10)
    shape = int((top-df.y.min())/10)+5,int((df.x.max()-left)/10)+5
    codes = ['']
    polys = []
    for sheet in SHEETS:
        with shapefile.Reader(str(CACHE/(sheet+'.zip'))) as src:
            for row in src.iterShapeRecords(bbox=(left,df.y.min()-50,df.x.max()+50,top)):
                mat = row.record.MATERIAL.strip()
                if mat not in codes:
                    codes.append(mat)
                polys.append((row.shape.__geo_interface__,codes.index(mat)))
    grid = rasterize(polys,out_shape=shape,transform=trans,dtype='uint8')
    return np.array(codes)[grid[((top-df.y)/10).astype(int),((df.x-left)/10).astype(int)]]


def imagery(df):
    if all((CACHE/f'{b}.npz').exists() for b in BANDS):
        return
    fetch(PC+'stac/v1/collections/landsat-c2-l2/items/'+SCENE,'scene.json')
    item = json.loads((CACHE/'scene.json').read_text())
    assert item['id']==SCENE
    token = requests.get(PC+'sas/v1/token/landsateuwest/landsat-c2',timeout=40).json()['token']
    def band(b):
        path = CACHE/f'{b}.npz'
        if path.exists():
            return
        href = item['assets'][b]['href']
        assert href.startswith('https://landsateuwest.blob.core.windows.net/landsat-c2/')
        squares = {}
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='3',
                          GDAL_HTTP_TIMEOUT='50',GDAL_HTTP_RETRY_DELAY='2'):
            try:
                with rasterio.open(href+'?'+token) as src:
                    assert src.crs.to_epsg()==32618 and src.res==(30,30)
                    for name,site in df.iterrows():
                        i,j = src.index(site.x,site.y)
                        squares[name] = src.read(1,window=Window(j-12,i-12,25,25),boundless=True,fill_value=0)
            except rasterio.errors.RasterioIOError:
                raise RuntimeError(f'{b}: raster read failed, check network and retry') from None
        np.savez_compressed(path,**squares)
        print('cached', b,flush=True)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(band,BANDS))


if __name__ == '__main__':
    download()
    sites = stations()
    imagery(sites)
    print('geology:',pd.Series(geology(sites)).value_counts().to_dict())
