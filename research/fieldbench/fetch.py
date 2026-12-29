"""Acquire only public source files. Use the checked-in manifest, never a survey's answer maps."""

import concurrent.futures
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results/groundwater/fieldbench"
CACHE = ROOT / "data/cache/round8"
CACHE.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def digest(file):
    with open(file, "rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def verified(path, entry):
    # Mendeley can regenerate ZIP timestamps without changing the member files.
    return digest(path) == entry["sha256"] or (
        entry["file"] == "maysan.zip" and hash_members(path) == entry["members"]
    )


def fetch(entry):
    path = CACHE / entry["file"]
    if not path.exists():
        tmp = path.with_suffix(path.suffix + ".part")
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "600", "--retry", "3", "-o", str(tmp), entry["url"]],
            check=True,
        )
        if not verified(tmp, entry):
            raise ValueError(f"Recheck changed source {path.name}")
        tmp.replace(path)
    if not verified(path, entry):
        raise ValueError(f"Source mismatch: {path.name}")
    print("verified", path.name, flush=True)


def hash_members(path):
    with zipfile.ZipFile(path) as z:
        return {f: hashlib.sha256(z.read(f)).hexdigest() for f in z.namelist()}


def verify(download=False):
    entries = json.loads((HERE / "sources.json").read_text())
    if not download:
        for e in entries:
            if not (CACHE / e["file"]).is_file():
                raise FileNotFoundError(f"Run fetch.py first. Missing {e['file']}")
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, entries))


if __name__ == "__main__":
    verify("--check" not in sys.argv)
