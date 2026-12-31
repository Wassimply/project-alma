"""Replay the reviewed public notebooks at Git HEAD. Run with Python 3.12.

Install the root requirements.txt first. No remote data or model calls are
required. This checks execution and embedded assertions, not exact renderings
or independent refits. As with any notebook runner, use only trusted code.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
OFFLINE = (
    "01_evaluation", "02_pumps", "03_pipe_transfer", "04_layout_shift",
    "06_test_strength", "07_groundwater_fusion", "08_raw_ground_motion",
    "09_duration_and_transfer", "10_landscape", "12_field_benchmarks",
    "13_sources_and_cohorts", "14_study09_design", "15_regional_benchmark",
    "16_multimodal_astra", "17_validation_and_cost", "18_study09_report",
    "19_study10_benchmark", "20_study11_ethiopia",
)


def export_snapshot(work):
    """Keep local edits, credentials and cached observations out of the replay."""
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    print(f"Replaying {commit} · Python {sys.version.split()[0]}", flush=True)
    archive = work / "snapshot.tar"
    subprocess.run(
        ["git", "archive", "--format=tar", "-o", str(archive), commit, "--",
         "data", "evals", "research", "notebooks", "results", "public/fonts"],
        cwd=ROOT, check=True,
    )
    snapshot = work / "snapshot"
    with tarfile.open(archive) as files:
        if any(not (f.isdir() or f.isfile()) for f in files):
            raise ValueError("Unexpected links or special files in export")
        files.extractall(snapshot, filter="data")
    # The first six notebooks have a Colab clone fallback when this is missing.
    if not (snapshot / "evals/score.py").is_file() or (snapshot / "data/cache").exists():
        raise ValueError("Expected complete public checkout without local cache")
    return snapshot / "notebooks"


def replay(work, source=None):
    directory = export_snapshot(work)
    selected = OFFLINE
    if source:
        payload = source.read_bytes()
        if hashlib.sha256(payload).hexdigest() != "a463159e0f77a2909508cb5e24bdc3320bdb976744cbd37469cdbd0c2655d9eb":
            raise ValueError("This is not the December 2026 WaterConnect snapshot. Review source changes separately.")
        data = directory.parent / "data/cache/south-australia-wells.json"
        data.parent.mkdir(parents=True, exist_ok=True)
        data.write_bytes(payload)
        selected = sorted((*OFFLINE, "05_position_baseline"))
    # Select this interpreter even when the user's default Python kernel differs.
    spec = work / "jupyter/kernels/alma"
    spec.mkdir(parents=True)
    (spec / "kernel.json").write_text(json.dumps({
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "ALMA replay", "language": "python",
    }))
    os.environ["JUPYTER_PATH"] = str(work / "jupyter")
    os.environ["JUPYTER_RUNTIME_DIR"] = str(work / "runtime")
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "LANG") if k in os.environ}
    env.update(HOME=str(work), USERPROFILE=str(work), IPYTHONDIR=str(work / "ipython"),
               MPLCONFIGDIR=str(work / "mpl"), PYTHONNOUSERSITE="1",
               JUPYTER_RUNTIME_DIR=str(work / "runtime"), GIT_ALLOW_PROTOCOL="")
    for path in sorted(directory.glob("*.ipynb")):
        if path.stem not in selected:
            reason = ("uses live WaterConnect data" if path.stem == "05_position_baseline"
                      else "pending offline review")
            print(f"SKIP {path.name} · {reason}", flush=True)
    for name in selected:
        path = directory / (name + ".ipynb")
        print(f"RUN  {path.name}", flush=True)
        if name == "07_groundwater_fusion":
            print("     Saved results only. Local observations and refitting skipped.", flush=True)
        book = nbformat.read(path, as_version=4)
        nbformat.validate(book)
        code = [cell for cell in book.cells if cell.cell_type == "code" and cell.source.strip()]
        if not code:
            raise ValueError(f"No code in {name}")
        for cell in code:
            cell.execution_count = None
            cell.outputs = []
        client = NotebookClient(book, kernel_name="alma", timeout=180, force_raise_errors=True)
        client.execute(cwd=str(directory), env=env)
        if any(cell.execution_count is None for cell in code):
            raise ValueError(f"Unexecuted code cell in {name}")
    print(f"PASS {len(selected)} notebooks · execution and assertions only")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--position-cache", type=Path, help="Local original WaterConnect export for Notebook 05")
    args = cli.parse_args()
    with TemporaryDirectory(prefix="alma-replay-") as temp:
        replay(Path(temp), args.position_cache)
