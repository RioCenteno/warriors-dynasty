"""Shared settings. Seasons are named by the year they start: 2014 = 2014-15."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
REFERENCE = ROOT / "data" / "reference"
DB = ROOT / "data" / "warriors.duckdb"
MANIFEST = ROOT / "data" / "manifest.csv"

SEASONS = range(2014, 2022)
DATASETS = ("nbastats", "pbpstats", "shotdetail")
BASE_URL = "https://raw.githubusercontent.com/shufinskiy/nba_data/main/datasets"

GSW = 1610612744
CORE = {
    "Stephen Curry": 201939,
    "Klay Thompson": 202691,
    "Draymond Green": 203110,
    "Kevin Durant": 201142,
}


def file_stem(dataset: str, season: int, playoffs: bool) -> str:
    return f"{dataset}_{'po_' if playoffs else ''}{season}"


def season_label(season: int) -> str:
    return f"{season}-{(season + 1) % 100:02d}"
