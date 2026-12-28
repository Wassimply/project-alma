"""Shared paths. Everything downloaded or derived stays in the ignored cache."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/arid"
OUT = ROOT / "results/groundwater/arid"
PACKAGES = ROOT / "data/cache/landscape/packages"  # lightgbm and numba, installed by Study 05
if str(PACKAGES) not in sys.path:
    sys.path.insert(0, str(PACKAGES))
CRS = 3577  # Australian Albers, metres
SOUTH, WEST, NORTH, EAST = -38.2, 128.9, -25.9, 141.1  # South Australia
CACHE.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
