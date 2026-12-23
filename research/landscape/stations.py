"""Published station lists: the seven known surveys with expert peaks, and the ten unused ones."""

import json
import re
import subprocess
import time

import numpy as np
import pandas as pd
from pyproj import Transformer

from common import CACHE, OLD

TO_UTM = Transformer.from_crs(4326, 32618, always_xy=True)
ITEMS = {
    "5fd13751d34e30b91239b85b": "delaware",
    "622b7450d34ec9f19eea42a7": "franklin",
    "5fd139c8d34e30b91239b873": "saratoga",
    "5fd124e8d34e30b91239b7b4": "broome",
    "5fd13450d34e30b91239b84c": "chenango",
    "5fd137e6d34e30b91239b85e": "orange",
    "5fd13917d34e30b91239b869": "rensselaer",
    "5fec9633d34ea5387defd5b4": "owasco",
    "5f8d7b6182ce32418791d3b5": "genesee",
    "5f8d7b2082ce32418791d3b2": "genesee",
    "621536f9d34e4465d409095e": "nyc_longisland",
}
LISTS = {
    "621536f9d34e4465d409095e": "HVSR_NewYorkCity_LIST.csv",
    "5d8cc317e4b0c4f70d0c7c87": "HVSR_Genesee_Valley_LIST.csv",
    "5fec9633d34ea5387defd5b4": "Owasco_HVSR_4.14.2021.csv",
    "5f3bdc5782ce8df5b6c6461f": "HVSR_2010.2019_3.25.22.csv",
}
PREFIX = dict(O="orange", RE="rensselaer", SA="saratoga", BM="broome", CN="chenango")
PREFIX |= dict(F="franklin", D="delaware", SQ="susquehanna")


def files(item):
    """Files of a ScienceBase item. The service often answers 502, so ask again."""
    p = CACHE / "items" / f"{item}.json"
    p.parent.mkdir(exist_ok=True)
    for k in range(8):
        if p.exists():
            try:
                d = json.loads(p.read_bytes())
                facets = [f for x in d.get("facets", []) for f in x.get("files", [])]
                return d.get("files", []) + facets
            except ValueError:
                pass
        url = f"https://www.sciencebase.gov/catalog/item/{item}?format=json"
        subprocess.run(["curl", "-sL", "-m", "90", "-o", str(p), url])
        time.sleep(1 + k)
    raise SystemExit("ScienceBase did not answer for " + item)


def table(item):
    p = CACHE / LISTS[item]
    for k in range(6):
        if p.exists() and p.stat().st_size > 1000:
            return p
        (f,) = [f for f in files(item) if f["name"] == LISTS[item]]
        subprocess.run(["curl", "-sL", "-m", "90", "-o", str(p), f["url"]])
        time.sleep(1 + k)
    raise SystemExit("no station list for " + item)


def key(s):
    return re.sub(r"[\s_]", "", str(s)).upper()


def well_name(v):
    """RE 123 and RE00123 are one well. Blank when the list names none."""
    m = re.match(r"^([A-Z]+)0*([1-9]\d*)", key(v))
    return m[1] + m[2] if m else re.sub(r"^(NAN|-+)$", "", key(v))


def number(v):
    return pd.to_numeric(v.astype(str).str.strip(), errors="coerce")


def degrees(v, digits=6):
    """Decimal degrees, or degrees, minutes and seconds packed in one number."""
    try:
        f = float(str(v).strip())
    except ValueError:
        return np.nan
    if abs(f) < 200:
        return f
    q = re.sub(r"\D", "", str(v).split(".")[0])[-digits:]
    return int(q[:2]) + int(q[2:4]) / 60 + int(q[4:]) / 3600


def fresh():
    """Unused stations. `rock` is a published answer: only the final scoring may read it."""
    a = pd.read_csv(table("5f3bdc5782ce8df5b6c6461f"), encoding="utf-8-sig")
    g = pd.read_csv(
        table("5d8cc317e4b0c4f70d0c7c87"), skiprows=2, encoding="cp1252", dtype=str
    )
    n = pd.read_csv(
        table("621536f9d34e4465d409095e"), skiprows=2, encoding="cp1252", dtype=str
    )
    o = pd.read_csv(table("5fec9633d34ea5387defd5b4"), skiprows=1, encoding="utf-8-sig")
    g, n = g[g["HVSR ID (1)"].notna()], n[n["HVSR site name"].notna()]
    code = a.HVSR_ID.str.extract(r"^([A-Z]+?)HVSR")[0]
    rows = [
        (
            a.HVSR_ID,
            a.LAT,
            a.LONG,
            a.PK_f_Hz,
            a.BR_DEP_LOG,
            a.WELL_ID,
            code.map(PREFIX),
        ),
        (
            g["HVSR ID (1)"],
            g.Latitude,
            g.Longitude,
            g["Peak resonance frequency (2)"],
            g["Reported depth to bedrock (6)"],
            g["USGS well name (4)"],
            "genesee",
        ),
        (
            n["HVSR site name"],
            n["Latitude (dd)"],
            n["Longitude (dd)"],
            n.iloc[:, 6],
            n.iloc[:, 10],
            n["Nearby well"],
            "nyc_longisland",
        ),
        (o.USGS_ID, o.Latitude, o.Longitude, o.Peak_f_Hz, None, None, "owasco"),
    ]
    out = []
    for site, lat, lon, f, rock, well, survey in rows:
        t = pd.DataFrame({"site": site.map(key), "lat": lat.map(degrees)})
        t["lon"], t["f_usgs"] = -lon.map(degrees).abs(), number(f)
        t["rock"] = number(rock) if rock is not None else np.nan
        t["well"] = well.map(well_name) if well is not None else ""
        t["survey"] = survey
        out.append(t)
    s = pd.concat(out, ignore_index=True)
    s = s[s.lat.between(40, 46) & s.lon.between(-80, -71)]
    s.loc[~(s.rock > 0), "rock"] = np.nan
    s["x"], s["y"] = TO_UTM.transform(s.lon, s.lat)
    return s.drop_duplicates("site").reset_index(drop=True)


KNOWN = {  # file, rows to skip, then columns: site, lat, lon, frequency, reported and estimated rock depth
    "tug": ("fusion/tug.csv", 2, 1, 3, 4, 9, 13, 10),
    "spring": ("raw/spring.csv", 1, 0, 1, 2, 8, 11, 13),
    "newfield": ("duration/newfield.csv", 2, 1, 2, 3, 8, 11, 9),
    "fallcreek": ("duration/fallcreek.csv", 2, 1, 2, 3, 6, 12, 9),
    "enfield": ("duration/enfield.csv", 1, 1, 3, 4, 9, 12, 10),
    "salmon": ("duration/salmon.csv", 1, 1, 2, 3, 9, 12, 14),
    "oneonta": ("raw/oneonta.csv", 1, 1, 3, 4, 7, 14, 9),
}


def known():
    """Development stations. `firm` marks peaks the experts gave without a question mark or limit."""

    def angle(v):
        k = [float(a) for a in re.findall(r"\d+\.?\d*", str(v))][:3]
        return float(np.dot(k, [1, 1 / 60, 1 / 3600][: len(k)]))

    def first(v):
        m = re.search(r"\d+\.?\d*", str(v).replace(",", ""))
        return float(m[0]) if m else np.nan

    def firm(v):
        return bool(re.match(r"^\s*\d", str(v))) and not re.search(r"[?~<>]", str(v))

    out = []
    for survey, (name, skip, site, lat, lon, f, rock, estimate) in KNOWN.items():
        d = pd.read_csv(OLD / name, skiprows=skip, encoding="latin1", dtype=str)
        d = d[d.iloc[:, site].astype(str).str.contains("HVSR")]
        t = pd.DataFrame({"survey": survey, "site": d.iloc[:, site].map(key)})
        t["lat"], t["lon"] = d.iloc[:, lat].map(angle), -d.iloc[:, lon].map(angle)
        t["f"], t["firm"] = d.iloc[:, f].map(first), d.iloc[:, f].map(firm)
        t["rock"] = [first(v) if firm(v) else np.nan for v in d.iloc[:, rock]]
        t["estimate"] = d.iloc[:, estimate].map(first)
        out.append(t)
    s = pd.concat(out, ignore_index=True)
    s = s[s.lat.between(41, 46) & s.lon.between(-80, -73)]
    s = s.drop_duplicates(["survey", "site"]).reset_index(drop=True)
    s["x"], s["y"] = TO_UTM.transform(s.lon, s.lat)
    return s
