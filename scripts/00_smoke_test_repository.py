# -*- coding: utf-8 -*-
"""Basic repository smoke test for the public replication package."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
required = [
    ROOT / "README.md",
    ROOT / "main.tex",
    ROOT / "data" / "full_dro_samplewise_summary.csv",
    ROOT / "data" / "uncertainty_samples_100.csv",
    ROOT / "scripts" / "25_make_final_paper_figures_from_samplewise.py",
    ROOT / "scripts" / "26_make_final_paper_tables_from_samplewise.py",
]
missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
if missing:
    raise FileNotFoundError("Missing required files: " + ", ".join(missing))

df = pd.read_csv(ROOT / "data" / "full_dro_samplewise_summary.csv", nrows=5)
needed_cols = {"year", "digital_case", "carbon_price_case", "sample_id", "cost_model_unit"}
if not needed_cols.issubset(df.columns):
    raise ValueError("full_dro_samplewise_summary.csv missing columns: " + str(sorted(needed_cols - set(df.columns))))

print("Repository smoke test passed.")
