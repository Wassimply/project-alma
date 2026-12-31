"""Create an offline Study 09 review archive from a fixed inventory. No cache traversal."""

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TITLE = "ALMA-Study-09"
DEST = ROOT / "output" / (TITLE + ".zip")
INVENTORY = {
    "": "LICENSE",
    "output/pdf": "ALMA-Study-09.pdf",
    "public/fonts": "Geist-Variable.woff2 GeistMono-Variable.woff2 LICENSE.txt",
    "research/study09": """
        DESIGN.md EVIDENCE.md PROTOCOL.md README.md requirements.txt release.py
        diagnostics.py eligibility.py evaluation.py paper.py notebooks.py
        astra.mjs malawi_earth.py malawi_sources.json scenes09.json pilots.py reader.py reader_hashes.json
        jangany.md jangany.py jangany_results.md
        quality.md quality.py quality_checks.md quality_checks.py quality_protocol.md quality_sources.py
        south_africa.md south_africa.py south_africa_results.md tanzania.md tanzania.py tanzania_protocol.md
    """,
    "research/study09/field": "README.md drilling.csv lab.csv predictions.csv pump_tests.csv register.csv trial.csv",
    "results/groundwater/study09": """
        astra_electrical.json astra_malawi.json diagnostics.json electrical_lock.json
        jangany.json malawi_lock.json pilots.json power.json quality.json quality_checks.json
        south_africa.json south_africa_picks.csv tanzania.json
    """,
    "notebooks": """
        13_sources_and_cohorts.ipynb 14_study09_design.ipynb 15_regional_benchmark.ipynb
        16_multimodal_astra.ipynb 17_validation_and_cost.ipynb 18_study09_report.ipynb
    """,
    "test": """
        test_study09.py test_study09_eligibility.py test_study09_jangany.py
        test_study09_quality.py test_study09_south_africa.py test_study09_tanzania.py
    """,
    # Study 08 modules and archived evidence required by research/study09/jangany.py,
    # its provenance checks, and the Maysan models. No raw sensor data or site crosswalks.
    "research/fieldbench": """
        benchmark.py earth.py fetch.py instruments.py pairs.py reader.py sensors.py surveys.py
        sources.json requirements.txt SOURCES.md
    """,
    "research/fieldbench/astra": "README.md run.mjs DESIGN.md",
    "results/groundwater/fieldbench/astra": "madagascar.csv plan.json responses.json",
}
INTRO = """# Project ALMA · Study 09

**Working paper and offline evidence for review** · 30 December 2026

1. [Read the six-page paper](output/pdf/ALMA-Study-09.pdf).
2. [Review the results, limits and replication instructions](research/study09/README.md).
3. [Explore the report notebook](notebooks/18_study09_report.ipynb) or [follow the source audit](notebooks/13_sources_and_cohorts.ipynb).

From this folder, verify the file manifest with `python research/study09/release.py --check` before rebuilding anything. The manifest identifies the exact files in the draft. It is an integrity check and carries no external timestamp or signature.

The six notebooks use anonymized exports. No OpenAI account is required to read or replay them. Only the Study 08 dependencies needed to audit existing results are included. Full acquisition requires separate source access. Third-party material remains subject to the terms described in the study notes.

These exploratory studies cannot establish where to drill, drinking safety or reliable supply. No fieldwork is underway.
"""
BASE = "2fba6169375b99f819454dec2b99749663372509"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def paths():
    return sorted(
        (Path(folder) / name).as_posix()
        for folder, names in INVENTORY.items()
        for name in names.split()
    )


def validate(path, data):
    if "/field/" in path and path.endswith(".csv") and len(data.splitlines()) != 1:
        raise ValueError(f"Field form contains rows: {path}")
    if path.endswith((".woff2", ".pdf")):
        return
    if re.search(
        rb"(?i)(?:sk-[a-z0-9_-]{24,}|/Users/[A-Za-z0-9_-]+/|-----BEGIN [A-Z ]*PRIVATE KEY-----|bearer [A-Za-z0-9_-]{16,})",
        data,
    ):
        raise ValueError(f"Check sensitive content: {path}")
    if path.endswith(".ipynb"):
        n = json.loads(data)
        for cell in n["cells"]:
            if cell["cell_type"] == "code" and cell["execution_count"] is None:
                raise ValueError(f"Unexecuted code: {path}")
            if any(
                o.get("output_type") == "error" or o.get("name") == "stderr"
                for o in cell.get("outputs", [])
            ):
                raise ValueError(f"Notebook execution error: {path}")


def build():
    files = {"START-HERE.md": INTRO.encode()}
    for path in paths():
        src = ROOT / path
        if src.resolve() != src or not src.is_file():
            raise ValueError(f"Unexpected or missing source: {path}")
        files[path] = src.read_bytes()
        validate(path, files[path])
    manifest = {
        "title": TITLE,
        "base_repository_revision": BASE,
        "status": "Local exploratory working draft. File digests identify the study changes over the base.",
        "model": "gpt-6.3-astra",
        "environments": {"python": "3.12.16", "node": "26.7.0"},
        "files_sha256": {p: sha(data) for p, data in files.items()},
    }
    files["manifest.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode()
    DEST.parent.mkdir(exist_ok=True)
    tmp = DEST.with_suffix(".zip.part")
    with zipfile.ZipFile(tmp, "w") as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(f"{TITLE}/{name}", (2026, 12, 30, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            archive.writestr(
                entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9
            )
    with zipfile.ZipFile(tmp) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(files):
            raise ValueError("Archive integrity failure")
    tmp.replace(DEST)
    print(
        f"{DEST.name} · {len(files)} files · {DEST.stat().st_size} bytes · {sha(DEST.read_bytes())}"
    )


def check():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    hashes = manifest["files_sha256"]
    if set(hashes) != set(paths()) | {"START-HERE.md"}:
        raise ValueError("Inventory changed")
    for p, h in hashes.items():
        if sha((ROOT / p).read_bytes()) != h:
            raise ValueError(f"Checksum mismatch: {p}")
    print(f"Verified all {len(hashes)} file digests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Check the extracted review package"
    )
    if parser.parse_args().check:
        check()
    else:
        build()
