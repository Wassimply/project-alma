"""Study 10. Run as modules from the project root. Only public checksums are tracked."""

import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from pyproj import Transformer
from rasterio.io import MemoryFile
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / "data/cache/study10"
OUT = ROOT / "results/groundwater/study10"
SEED = 102026
B = 5000


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(path, d):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(d, indent=2, allow_nan=False, default=lambda v: v.tolist()) + "\n"
    )


def sources(country):
    for name, obj in json.loads((HERE / "sources.json").read_text()).items():
        if (
            (
                country == "ghana"
                and (name in ["gh.pdf", "acc.zip"] or name.endswith(".gz"))
            )
            or (country == "kenya" and name in ["acc.zip", "gem.geojson", "hoa.zip"])
            or (country == "register" and name == "batch.pdf")
        ):
            yield CACHE / name, obj
    if country == "kenya":
        for s in json.loads(
            (HERE.parent / "fieldbench/kenya_sources.json").read_text()
        ):
            if s["file"].endswith((".gz", "_cleaned.csv")):
                yield CACHE.parent / "round8" / s["file"], s
        for name, obj in json.loads(
            (HERE.parent / "study09/malawi_sources.json").read_text()
        )["files"].items():
            if name.startswith("chirps"):
                yield CACHE.parent / "study09/malawi" / name, obj
    if country == "quality":
        from research.study09.quality_checks import DIGEST, URL, src

        from .lodwar import SOURCES

        for k, (u, d) in SOURCES.items():
            yield CACHE.parent / "lodwar_check" / (k + ".xlsx"), dict(url=u, sha256=d)
        yield src.CACHE / "mosul.pdf", dict(url=URL, sha256=DIGEST)


def check(country, fetch=False):
    for file, obj in sources(country):
        if fetch and not file.exists():
            file.parent.mkdir(parents=True, exist_ok=True)
            tmp = file.with_suffix(file.suffix + ".part")
            subprocess.run(
                ["curl", "-fsSL", "--retry", "2", obj["url"], "-o", str(tmp)],
                check=True,
            )
            if digest(tmp) != obj["sha256"]:
                raise ValueError(f"Version mismatch {file.name}")
            tmp.replace(file)
        if digest(file) != obj["sha256"]:
            raise ValueError(f"Check {file.name}")


def xy(points, epsg):
    return np.column_stack(
        Transformer.from_crs(4326, epsg, always_xy=True).transform(*points.T)
    )


def cells(points, width):
    return np.array([f"{a},{b}" for a, b in np.floor(points / width).astype(int)])


def terrain(points, ghana=False):
    # Same windows as Study 08. Omit void cells. Allow adjacent tiles at boundaries.
    paths = [
        p
        for p, _ in sources("ghana" if ghana else "kenya")
        if p.name.endswith(".hgt.gz")
    ]
    top, left, h, w = (12, -1, 2, 2) if ghana else (6, 34, 5, 6)
    grid = np.full((h * 3600 + 1, w * 3600 + 1), -32768, np.int16)
    for p in paths:
        r = (top - 1 - int(p.name[1:3])) * 3600
        c = ((1 if p.name[3] == "E" else -1) * int(p.name[4:7]) - left) * 3600
        with gzip.open(p, "rb") as f:
            grid[r : r + 3601, c : c + 3601] = np.frombuffer(
                f.read(), dtype=">i2"
            ).reshape(3601, 3601)
    rows = []
    for lon, lat in points:
        r, c = round((top - lat) * 3600), round((lon - left) * 3600)
        level = float(grid[r, c])
        assert level > -32000
        vals = [level]
        for s in (4, 15, 50, 150):
            a = grid[r - s : r + s + 1, c - s : c + s + 1]
            assert a.shape == (s * 2 + 1, s * 2 + 1)
            a = a[a > -32000].astype(float)
            vals.extend(
                [a.mean(), a.std(), level - a.mean(), level - a.min(), a.max() - level]
            )
        rows.append(vals)
    return np.array(rows)


def rivers(points):
    # Values are upstream 15 arcsecond cell counts, not measured discharge.
    with (
        ZipFile(CACHE / "acc.zip") as z,
        MemoryFile(z.read("hyd_af_acc_15s.tif")) as mem,
        mem.open() as ds,
    ):
        rows = []
        for lon, lat in points:
            r, c = ds.index(lon, lat)
            a = ds.read(1, window=Window(c - 6, r - 6, 13, 13), masked=True)
            rows.append([a[6, 6], a[5:8, 5:8].max(), a.max()])
    values = np.asarray(rows, float)
    assert np.isfinite(values).all() and values.min() >= 0
    return np.log1p(values)


if __name__ == "__main__":
    for name in ["ghana", "kenya", "quality", "register"]:
        check(name, "--fetch" in sys.argv)
        print(name, "verified")
