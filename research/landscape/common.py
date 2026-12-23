"""Shared paths and the map grid. Everything downloaded or derived stays in the ignored cache."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/landscape"
OLD = ROOT / "data/cache"  # recordings and geology downloaded by the earlier studies
OUT = ROOT / "results/groundwater/landscape"
LEFT, TOP, RIGHT, BOTTOM = 95000, 5005000, 780000, 4470000  # New York, UTM 18N, metres
WELLS = "https://data.ny.gov/resource/6gke-uhe4.csv"
CACHE.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
