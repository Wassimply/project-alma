"""Form matched cohorts, inputs, and buffered spatial folds for all models."""
from functools import lru_cache
import json
import numpy as np
from scipy.spatial.distance import cdist

from sources import CACHE, BANDS, match, stations, geology
from signals import F


@lru_cache(maxsize=1)
def prepared():
    sites = stations()
    sites['unit'] = geology(sites)
    with np.load(CACHE/'spectra.npz') as raw:
        sites['curve'] = [raw[k][1:] for k in sites.index]
    stacks = []
    for b in BANDS:
        with np.load(CACHE/f'{b}.npz') as data:
            stacks.append(np.stack([data[k] for k in sites.index]))
    red, green, nir, swir, qa, sat = stacks
    # Collection 2 L2: mask fill, cloud, shadow, snow, saturation and dropped pixels.
    good = ((qa & 63)==0) & (sat==0) & (np.min(stacks[:4],axis=0)>0)
    refl = np.stack(stacks[:4],axis=-1)*.0000275-.2
    refl[~good] = np.nan
    sites['patch'] = list(refl)
    sites['valid'] = (good.mean(axis=(1,2))>=.8) & sites.unit.ne('')
    return sites


def cohort(radius=250):
    checks = json.loads((CACHE/'audit.json').read_text())
    s = prepared()
    d = match(s.loc[[k for k in s.index if not checks[k]]],radius)
    return d[d.valid].copy()


def matrices(d):
    patch = np.stack(d.patch)
    means = np.nanmedian(patch,axis=(1,2))
    sat = np.column_stack([means,np.nanstd(patch,axis=(1,2))])
    hv = np.stack(d.curve)
    vib = np.column_stack([np.log(hv).reshape(len(d),8,8).mean(axis=2),
                           F[hv.argmax(axis=1)],hv.max(axis=1)])
    units = (d.unit.to_numpy()[:,None]==np.unique(d.unit)).astype(float)
    return {'position':d[['x','y']].to_numpy(), 'satellite':sat, 'vibration':vib,
            'geology':units,'satellite_geology':np.c_[sat,units],
            'fusion':np.c_[sat,units,vib]}


def separated(d, test, buffer=1000):
    test = np.asarray(test)
    pos = d[['x','y','wx','wy']].to_numpy().reshape(-1,2)
    pairs = cdist(pos,pos).reshape(len(d),2,len(d),2).min(axis=(1,3))
    train = np.flatnonzero(pairs[:,test].min(axis=1)>buffer)
    assert not set(train).intersection(test) and len(train)>=2
    return train,test


def blocks(d):
    n = min(10,(len(d)+2)//3)
    south,middle = np.array_split(np.arange(len(d)-n),2)
    return {k:separated(d,t) for k,t in [('north',np.arange(len(d)-n,len(d))),
                                         ('middle',middle),('south',south)]}
