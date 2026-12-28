"""AlphaEarth annual satellite embeddings (2018) at points in South Australia.

Source: https://data.source.coop/tge-labs/aef/v1/annual/ (CC BY 4.0). 64 numbers per 10 m pixel.
Read here from the 80 m overview: the value at the point and the mean within 240 m, as in Study 05,
where the base was 40 m. The index file is 800 MB; only its last part, which holds the Australian
zones, is fetched (see data/cache/arid/aef/tiles2018.json).
"""

import concurrent.futures as cf
import json
import os

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer

from common import CACHE

os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="8", GDAL_HTTP_RETRY_DELAY="3")
DIR = CACHE / "aef"


def sample(lon, lat, level=2):
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    tiles = json.loads((DIR / "tiles2018.json").read_text())

    def tile(r):
        k = (
            (lon > float(r["wgs84_west"]) - 0.02)
            & (lon < float(r["wgs84_east"]) + 0.02)
            & (lat > float(r["wgs84_south"]) - 0.02)
            & (lat < float(r["wgs84_north"]) + 0.02)
        )
        if not k.any():
            return np.empty(0, int), None
        url = "/vsicurl/https://data.source.coop/" + r["path"].split("opendata.source.coop/")[1]
        for attempt in range(4):
            try:
                with rasterio.open(url, overview_level=level) as s:
                    to = Transformer.from_crs(4326, s.crs, always_xy=True)
                    x, y = to.transform(lon[k], lat[k])
                    c = (x - s.transform.c) / s.transform.a
                    q = (y - s.transform.f) / s.transform.e
                    ok = (c >= 3) & (c < s.width - 3) & (q >= 3) & (q < s.height - 3)
                    i = np.where(k)[0][ok]
                    if not len(i):
                        return i, None
                    a = s.read()
                break
            except Exception as e:  # network hiccup
                if attempt == 3:
                    print("failed", r["path"], e, flush=True)
                    return np.empty(0, int), None
        v = a.astype("float32")
        v = np.sign(v) * (v / 127.5) ** 2
        v[:, a[0] == -128] = np.nan
        c, q = c[ok].astype(int), q[ok].astype(int)
        around, n = np.zeros((len(i), 64), "float32"), 0
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                zz = v[:, q + dy, c + dx].T
                around += np.nan_to_num(zz)
                n = n + np.isfinite(zz[:, :1])
        return i, np.c_[v[:, q, c].T, around / np.maximum(n, 1)]

    out = np.full((len(lon), 128), np.nan, "float32")
    with cf.ThreadPoolExecutor(8) as p:
        for i, v in p.map(tile, tiles):
            if len(i):
                fill = np.isnan(out[i, 0])
                out[i[fill]] = v[fill]
    return pd.DataFrame(out, columns=[f"sat{j}" for j in range(128)])


if __name__ == "__main__":
    p = pd.read_csv(CACHE / "probe_points.csv").head(60)
    f = sample(p.lon.to_numpy(), p.lat.to_numpy())
    print(f.notna().mean().mean(), f.iloc[:3, :6])
