"""Audit the identity of each velocity trace independently of well outcomes."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
import re
import zipfile

import numpy as np
import pandas as pd

from signals import CACHE
from sources import UTM


def audit():
    catalog = pd.read_csv(CACHE/'tug.csv',encoding='cp1252',skiprows=2,nrows=139)
    catalog.index = catalog['HVSR site name']
    rows = {}
    fingerprints = {}
    with zipfile.ZipFile(CACHE/'tug.zip') as z:
        for f in z.namelist():
            if not f.endswith('.dat'):
                continue
            site = f.split('/')[-2]
            row = catalog.loc[site]
            head,body = z.read(f).rsplit(b'[mm/s]',1)
            fingerprints[site] = sha256(body.split(b'\n',1)[1]).hexdigest()
            h = head.decode('cp1252')
            flags = []
            if not re.search(r'Site ID:\s*'+site+r'\b',h,re.I):
                flags.append('id')
            day = datetime.strptime(row['Date surveyed'],'%m/%d/%Y').strftime('%d/%m/%y')
            if not re.search('Start recording:\\s+'+day+r'\s',h):
                flags.append('date')
            coords = re.findall(r'(?:Latitude|Longitude):\s+([0-9]+)°\s*([\d.]+)',h)
            if len(coords)!=2:
                flags.append('missing_gps')
            else:
                lat,lon = [int(a)+float(b)/60 for a,b in coords]
                def angle(text):
                    return np.dot(list(map(float,re.findall(r'[\d.]+',text))),[1,1/60,1/3600])
                pred = UTM.transform(-lon,lat)
                known = UTM.transform(-angle(row.Longitude),angle(row.Latitude))
                if np.linalg.norm(np.subtract(pred,known))>50:
                    flags.append('gps')
            rows[site] = flags
    counts = Counter(fingerprints.values())
    for k,v in fingerprints.items():
        if counts[v]>1:
            rows[k].append('duplicate')
    (CACHE/'audit.json').write_text(json.dumps(rows,indent=2))
    print(len(rows),'records,',len(counts),'unique,',sum(not v for v in rows.values()),'pass',Counter(t for r in rows.values() for t in r))


if __name__=='__main__':
    audit()
