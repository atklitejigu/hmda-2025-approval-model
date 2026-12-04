"""Paths and settings used by every script in the project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "data" / "raw" / "HMDA_2025_MSA_11694_Raw.csv"
MODEL_SAMPLE = ROOT / "data" / "processed" / "model_sample.csv"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"

for folder in (MODEL_SAMPLE.parent, TABLES, FIGURES):
    folder.mkdir(parents=True, exist_ok=True)

# Comparison groups for the models
BASE_RACE = "White"
BASE_INCOME = "Under $75K"

INCOME_ORDER = ["Under $75K", "$75K to $150K", "$150K to $250K", "Over $250K"]
RACE_ORDER = ["White", "Asian", "Hispanic or Latino", "Black", "Joint"]

# Groups smaller than this are not reported
MIN_CELL = 30
