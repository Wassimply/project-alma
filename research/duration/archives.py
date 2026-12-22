"""Retrieve new USGS records. No yield labels or well IDs are requested."""

import hashlib
import zipfile
import subprocess
from catalog import CACHE, REGIONS, files
from concurrent.futures import ThreadPoolExecutor
from screen import candidates


def jobs():
    for name in REGIONS:
        sites = set(candidates(name).index)
        for f in files(name):
            if not f["name"].endswith(".zip") or f["size"] < 100000:
                continue
            if name == "enfield" and f["name"][:-4] not in sites:
                continue
            yield f


def fetch(f):
    p = CACHE / f["name"]
    if not p.exists():
        part = p.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                "--connect-timeout",
                "30",
                "--max-time",
                "1200",
                "-C",
                "-",
                f["url"],
                "-o",
                str(part),
            ],
            check=True,
        )
        if part.stat().st_size != f["size"]:
            raise ValueError("size mismatch " + p.name)
        part.replace(p)
    if f.get("checksum") and f["checksum"]["type"] == "MD5":
        with p.open("rb") as file:
            assert (
                hashlib.file_digest(file, "md5").hexdigest() == f["checksum"]["value"]
            )
    with zipfile.ZipFile(p) as z:
        dats = [s for s in z.namelist() if s.lower().endswith(".dat")]
        print(p.name, len(dats), dats[:1], flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        for t in [
            pool.submit(fetch, f) for f in sorted(jobs(), key=lambda f: -f["size"])
        ]:
            t.result()
