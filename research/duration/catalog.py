"""New public survey screen. The NY query omits yield values entirely."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import md5
import json
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/duration"
CACHE.mkdir(exist_ok=True, parents=True)
REGIONS = {
    "enfield": "p9zftdfy",
    "newfield": "p9n6az4e",
    "fallcreek": "p13mdjsf",
    "salmon": "p946da5g",
}


def download(name, url, checksum=None, params=None):
    file = CACHE / name
    if not file.exists():
        r = requests.get(url, params=params, timeout=(20, 150))
        r.raise_for_status()
        if not r.content:
            raise ValueError(f"empty response for {name}")
        if checksum and md5(r.content).hexdigest() != checksum:
            raise ValueError(name)
        file.write_bytes(r.content)
    if checksum and md5(file.read_bytes()).hexdigest() != checksum:
        raise ValueError(name)
    return file


def files(name):
    key = REGIONS[name]
    meta = json.loads(
        download(
            key + "-doi.json", "https://api.datacite.org/dois/10.5066/" + key.upper()
        ).read_text()
    )
    path = download(key + ".json", meta["data"]["attributes"]["url"] + "?format=json")
    return json.loads(path.read_text())["files"]


def catalog(name):
    (f,) = [x for x in files(name) if x["name"].endswith(".csv")]
    download(name + ".csv", f["url"], (f.get("checksum") or {}).get("value"))


def inventory():
    with ThreadPoolExecutor(5) as pool:
        futures = [pool.submit(catalog, n) for n in REGIONS]
        for name, (s, n, w, e) in [
            ("south", (42.1, 42.8, -76.95, -75.8)),
            ("north", (44.3, 45.1, -74.8, -73.75)),
        ]:
            params = {
                "$select": "dec_well_number,latitude,longitude",
                "$where": f"latitude between {s} and {n} and longitude between {w} and {e} and yield_test_average_discharge >= 0",
                "$order": "dec_well_number",
                "$limit": 50000,
            }
            futures.append(
                pool.submit(
                    download,
                    name + ".csv",
                    "https://data.ny.gov/resource/6gke-uhe4.csv",
                    params=params,
                )
            )
        futures.append(
            pool.submit(
                download,
                "tt.txt",
                "https://geofon.gfz.de/fdsnws/station/1/query",
                params={"net": "TT", "level": "channel", "format": "text"},
            )
        )
        for t in futures:
            t.result()


if __name__ == "__main__":
    inventory()
