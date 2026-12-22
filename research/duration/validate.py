"""Independent archive audit and secondary borehole depth diagnostic."""

from collections import Counter
from datetime import datetime
import hashlib
import re
import zipfile
import numpy as np
import pandas as pd
from pyproj import Geod
from catalog import CACHE, REGIONS
import json
from screen import stations, candidates
from build import OUT, crop
from signals import F, spectrum
from evaluate import measure

DISTANCE = Geod(ellps="WGS84")


def check(site, row, data):
    if data.startswith(b"SESAME ASCII") and b"Latitude" not in data[:300]:
        return None, "GPS missing"
    h, v = data.split(b"[mm/s]", 1)
    units, body = v.split(b"\n", 1)
    a = (
        np.fromstring(body.decode("ascii"), sep=" ")
        .reshape(-1, 3 + units.count(b"[g]"))[:, :3]
        .copy()
    )
    sig = hashlib.sha256(a.tobytes()).hexdigest()
    if (
        not re.search(rb"Sampling rate:\s+128 Hz", h)
        or not re.search(rb"NS\s+EW\s+Z\s+", h)
        or units.count(b"[mm/s]") != 2
    ):
        return sig, "format"
    if len(a) < 1780 * 128 or not np.isfinite(a).all() or not (a.std(0) > 0).all():
        return sig, "signal"
    if row is None:
        return sig, "folder"
    header = h.decode("latin1")
    ids = re.findall(r"[A-Z]+HVSR\s*\d+[A-Z]?", header.splitlines()[0].upper())
    if ids and site not in [s.replace(" ", "") for s in ids]:
        return sig, "ID"
    date = str(row.get("Date surveyed", row.get("Date"))).strip()
    start = datetime.strptime(date, "%m/%d/%Y")
    if not any(
        re.search(r"Start recording:\s+" + start.strftime(fmt) + r"\s", header)
        for fmt in ["%d/%m/%Y", "%d/%m/%y"]
    ):
        return sig, "date"
    coords = re.findall(r"(?:Latitude|Longitude):\s+(\d+)°\s*([\d.]+)\s*([NW])", header)
    if len(coords) != 2:
        return sig, "GPS missing"
    lat, lon = [
        (int(d) + float(m) / 60) * (1 if t == "N" else -1) for d, m, t in coords
    ]
    if DISTANCE.inv(row.lon, row.lat, lon, lat)[2] > 50:
        return sig, "GPS mismatch"
    features = {}
    for t in [250, 1740]:
        hv, _ = spectrum(crop(a, t + 40))
        features[str(t)] = [
            float(F[hv.argmax()]),
            *np.log(hv.reshape(8, 8)).mean(1).tolist(),
        ]
    return sig, features


def label(row):
    q = row.get("Depth qualifier", np.nan)
    if not pd.isna(q) and str(q).strip() not in ("", "="):
        return None
    text = str(
        next(v for k, v in row.items() if k.startswith(("Reported depth", "BR_rprtd")))
    ).strip()
    well = (
        str(row.get("Nearby well", row.get("Near_well")))
        .strip()
        .replace(" ", "")
        .upper()
    )
    if (
        not re.fullmatch(r"\d+(\.\d+)?", text)
        or float(text) <= 0
        or not re.search("[0-9]", well)
    ):
        return None
    return well, float(text)


def assess():
    tables = {k: stations(k) for k in REGIONS}
    records = []
    for name in REGIONS:
        table = tables[name]
        assert table.index.is_unique
        paths = {
            "salmon": ["FHVSRXX.zip"],
            "fallcreek": ["HVSR_LowerFallCreek_reports.zip"],
            "newfield": ["TMHVSRxx.zip"],
            "enfield": [s + ".zip" for s in candidates("enfield").index],
        }
        for p in paths[name]:
            with zipfile.ZipFile(CACHE / p) as z:
                for f in z.namelist():
                    if not f.lower().endswith(".dat"):
                        continue
                    site = f.split("/")[-2].replace(" ", "").upper()
                    row = table.loc[site] if site in table.index else None
                    try:
                        sig, result = check(site, row, z.read(f))
                    except ValueError as e:
                        print(name, site, str(e)[:45])
                        sig, result = None, "unreadable"
                    records.append((name, site, sig, result))
        print(name, "read", flush=True)
    counts = Counter(r[2] for r in records)
    sites = Counter(r[:2] for r in records)
    ok = {name: {} for name in REGIONS}
    flags = {name: {} for name in REGIONS}
    for name, site, sig, result in records:
        if sig and counts[sig] > 1:
            result = "duplicate"
        if sites[name, site] > 1:
            result = "ambiguous"
        if isinstance(result, str):
            flags[name][site] = result
        else:
            ok[name][site] = result
    (CACHE / "verified.json").write_text(json.dumps(ok))
    (CACHE / "flags.json").write_text(json.dumps(flags))
    summary = {}
    parts = {"250": [], "1740": []}
    for name in REGIONS:
        cand = candidates(name)
        matched = cand.loc[cand.index.isin(ok[name])]
        seen = set()
        obs = {}
        for site in sorted(ok[name]):
            y = label(tables[name].loc[site])
            if not y or y[0] in seen:
                continue
            seen.add(y[0])
            obs[site] = y[1]
        s = dict(
            valid_records=len(ok[name]),
            candidate_matches=len(cand),
            accepted=len(matched),
            accepted_within_100m=int((matched.distance <= 100).sum()),
            exclusion_reasons=dict(
                Counter(
                    flags[name].get(site, "missing")
                    for site in cand.index
                    if site not in ok[name]
                )
            ),
            bedrock_records=len(obs),
        )
        if len(set(obs.values())) > 1:
            for key in parts:
                v = (
                    np.array(list(obs.values())),
                    np.array([-np.log(ok[name][site][key][0]) for site in obs]),
                )
                s[key] = measure([v])
                parts[key].append(v)
        print(
            name,
            s["accepted"],
            s["bedrock_records"],
            s.get("1740", {}).get("concordance"),
            s["exclusion_reasons"],
        )
        summary[name] = s
    summary["combined"] = {k: measure(v) for k, v in parts.items()}
    print(summary["combined"])
    (OUT / "audit.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    assess()
