"""Private source extraction for the five salinity pilots in Study 09A."""

import gzip
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / "data/cache/study09/quality"
ROUND8 = ROOT / "data/cache/round8"
IAEA = "https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/"
FILES = {
    "sbz.pdf": (
        IAEA + "2010/hichem%20yengui%202010.pdf",
        "17ee56b3bcb47d120f40f0f72d85acf45d27e2e4eb4ce654a6579b29a889e5d6",
    ),
    "ci.pdf": (
        IAEA + "2016/Dhaoui%20et%20al%20JEnvRad%202016.pdf",
        "9c888a198134eded9fd333f44ae9890f6390aa4cb8b440a6d8d0e646414de7a6",
    ),
    "rejim.pdf": (
        IAEA + "2014/Jarraya%20et%20al%20JHydroEnvRes%202014.pdf",
        "499bfe401ccc810f662c0f9e1e9c36d5e7361ba4864dde55bc364a5a83cf7d44",
    ),
    "ouss.pdf": (
        IAEA + "2016/Ben%20Ammar%20et%20al%20EnvEarthSc%202016.pdf",
        "f88fc10d8cb05892c43308370d054e93dc3f54b27e2366792d3eb9b5a5bf2558",
    ),
    "erbil.pdf": (
        "https://mdpi-res.com/d_attachment/water/water-14-02783/article_deploy/water-14-02783-v2.pdf",
        "21f5a1eb71eb64c9f5f8d0968729282a0ae1a6b1f3543ad163e02e29e6c12b36",
    ),
}
OLD = {"maysan.zip"} | {f"N{y}E0{x}.hgt.gz" for y in [31, 32] for x in [46, 47]}
for src in json.loads((HERE.parent / "fieldbench/sources.json").read_text()):
    if src["file"] in OLD:
        FILES[src["file"]] = (src["url"], src["sha256"])


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source(name):
    existing = ROUND8 / name
    return existing if name in OLD and existing.is_file() else CACHE / name


def check_files(fetch=False):
    if not OLD <= FILES.keys():
        raise ValueError("Incomplete source list")
    CACHE.mkdir(exist_ok=True, parents=True)
    for name, (url, digest) in FILES.items():
        path = source(name)
        if fetch and not path.exists():
            subprocess.run(["curl", "-fsSL", "--max-time", "120", url, "-o", str(path)], check=True)
        if sha(path) != digest:
            raise ValueError(f"Unrecognized source {name}, check version")


def lines(name, *pages):
    doc = PdfReader(source(name + ".pdf"))
    return [line for i in pages for line in doc.pages[i - 1].extract_text().splitlines()]


def numbered(name, *pages):
    return [s.split() for s in lines(name, *pages) if re.match(r"^\d{1,2} ", s)]


def check_ids(rows, n):
    if sorted(int(row[0]) for row in rows) != list(range(1, n + 1)):
        raise ValueError(f"Expected {n} unique numbered rows")


def sbz():
    # Total depths and TDS use a thousands separator. The table continues on p.6.
    rows = re.findall(r"\b([BW]\.\d+) (\d+) (\d,\d{3}) ", "\n".join(lines("sbz", 5, 6)))
    ids = {f"{prefix}.{k + 1}" for prefix, n in [("B", 14), ("W", 24)] for k in range(n)}
    if len(rows) != 38 or {r[0] for r in rows} != ids:
        raise ValueError("Sidi Bouzid extraction changed")
    return [(float(d), float(t.replace(",", ""))) for _, d, t in rows]


def ci():
    rows = numbered("ci", 4)
    check_ids(rows, 25)
    # Names have variable length. The last fourteen values start at total depth.
    return [(float(r[-14]), float(r[-12])) for r in rows]


def rejim():
    rows = numbered("rejim", 5)
    check_ids(rows[:25], 25)
    check_ids(rows[25:], 6)
    # Only the first 19 rows supply total depth. The final location spans two tokens.
    out = []
    for i, r in enumerate(rows[:19], 1):
        start = 4 if i == 19 else 3
        if r[start - 1] != "1" or not r[-1].isdigit() or float(r[-1]) <= 100:
            raise ValueError("Rejim Maatoug column shift")
        out.append((float(r[-1]), float(r[start + 7])))
    return out


def oussja():
    rows = numbered("ouss", 6, 7, 8)
    check_ids(rows, 70)
    if any(len(r) != 20 for r in rows):
        raise ValueError("Oussja column shift")
    # Table 1 and methods. Ignore the static level, TDS and all chemistry except EC.
    return [
        (float(r[3]), float(r[1]), 1000 * float(r[6]))
        for r in rows
        if "nd" not in (r[3], r[1], r[6])
    ]


def erbil():
    loc = numbered("erbil", 5)[:16]
    obs = numbered("erbil", 9)[:16]
    check_ids(loc, 16)
    check_ids(obs, 16)
    ec = {r[0]: float(r[-12]) for r in obs}
    if any(not 5 < float(r[-11]) < 11 for r in obs):
        raise ValueError("Erbil columns shifted")
    return [(float(r[-1]), float(r[-2]), ec[r[0]]) for r in loc]


def target_tables():
    data = {}
    for name, reader, n, target in [
        ("Sidi Bouzid", sbz, 38, "tds"),
        ("Continental Intercalaire", ci, 25, "tds"),
        ("Rejim Maatoug", rejim, 31, "tds"),
        ("Oussja", oussja, 70, "ec"),
        ("Erbil", erbil, 16, "ec"),
    ]:
        cols = ["depth", target] if target == "tds" else ["depth", "elevation", target]
        table = pd.DataFrame(reader(), columns=cols)
        if not np.isfinite(table.values).all() or not (table[["depth", target]] > 0).all().all():
            raise ValueError(f"Invalid {name} records")
        data[name] = (target, n, table)
    return data


def train_table():
    with zipfile.ZipFile(source("maysan.zip")) as z:
        frame = pd.read_csv(z.open(next(k for k in z.namelist() if k.endswith(".csv"))))
    d = frame.sort_values(["Well_depth_m", "Well_ID"]).drop_duplicates(
        ["Longitude_dd", "Latitude_dd"]
    )
    # Nearest Skadi sample, using only the DEM elevation, no derived chemistry surfaces.
    lon, lat = d.Longitude_dd.to_numpy(), d.Latitude_dd.to_numpy()
    altitude = np.full(len(d), np.nan)
    for name in sorted(OLD - {"maysan.zip"}):
        x, y = int(name[4:7]), int(name[1:3])
        use = (np.floor(lon) == x) & (np.floor(lat) == y)
        with gzip.open(source(name), "rb") as stream:
            tile = np.frombuffer(stream.read(), dtype=">i2").reshape((3601, 3601))
        row = np.rint((y + 1 - lat[use]) * 3600).astype(int)
        col = np.rint((lon[use] - x) * 3600).astype(int)
        altitude[use] = tile[row, col]
    if not np.isfinite(altitude).all() or min(altitude) < -32000:
        raise ValueError("Missing terrain samples")
    return pd.DataFrame(
        {"depth": d.Well_depth_m, "elevation": altitude, "tds": d.TDS_mg_L, "ec": d.EC_uS_cm}
    ).reset_index(drop=True)
