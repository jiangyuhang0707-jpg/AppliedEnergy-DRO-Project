# -*- coding: utf-8 -*-
"""
27_build_uncertainty_samples.py

Build 100 Latin-hypercube uncertainty samples from renewable-cost and demand-growth
envelopes. This script is optional for the public replication package because the
final uncertainty sample table used for the paper is already included in data/.

Required optional raw inputs:
    data/raw/atb_renewable_cost_envelope.csv
    data/raw/china_demand_growth_envelope.csv

Output:
    data/uncertainty_samples_100.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd


def find_project_root() -> Path:
    here = Path(__file__).resolve()
    if here.parent.name in {"scripts", "02_scripts"}:
        return here.parent.parent
    return Path.cwd().resolve()


ROOT = find_project_root()
RAW_CANDIDATES = [ROOT / "data" / "raw", ROOT / "03_data" / "raw"]
RAW = next((p for p in RAW_CANDIDATES if p.exists()), RAW_CANDIDATES[0])
OUT = ROOT / "data"
OUT.mkdir(parents=True, exist_ok=True)

N_SAMPLES = 100
SEED = 20260519


def lhs_uniform(n: int, rng: np.random.Generator) -> np.ndarray:
    cut = np.linspace(0, 1, n + 1)
    u = rng.uniform(cut[:-1], cut[1:])
    rng.shuffle(u)
    return u


def triangular_ppf(u: np.ndarray, low: float, mode: float, high: float) -> np.ndarray:
    if not (low <= mode <= high):
        raise ValueError(f"Invalid triangular parameters: low={low}, mode={mode}, high={high}")
    if np.isclose(low, high):
        return np.full_like(u, low, dtype=float)
    c = (mode - low) / (high - low)
    x = np.empty_like(u, dtype=float)
    left = u < c
    x[left] = low + np.sqrt(u[left] * (high - low) * (mode - low))
    x[~left] = high - np.sqrt((1 - u[~left]) * (high - low) * (high - mode))
    return x


def main() -> None:
    rng = np.random.default_rng(SEED)
    cost_path = RAW / "atb_renewable_cost_envelope.csv"
    demand_path = RAW / "china_demand_growth_envelope.csv"

    if not cost_path.exists() or not demand_path.exists():
        raise FileNotFoundError(
            "Raw uncertainty envelope files were not found. The paper-ready sample table "
            "is already included as data/uncertainty_samples_100.csv. To regenerate it "
            "from scratch, add data/raw/atb_renewable_cost_envelope.csv with columns "
            "technology,year,advanced,moderate,conservative and "
            "data/raw/china_demand_growth_envelope.csv with columns year,low,central,high."
        )

    cost = pd.read_csv(cost_path)
    demand = pd.read_csv(demand_path)
    required_cost_cols = {"technology", "year", "advanced", "moderate", "conservative"}
    required_demand_cols = {"year", "low", "central", "high"}
    if not required_cost_cols.issubset(cost.columns):
        raise ValueError(f"Cost CSV must contain columns: {sorted(required_cost_cols)}")
    if not required_demand_cols.issubset(demand.columns):
        raise ValueError(f"Demand CSV must contain columns: {sorted(required_demand_cols)}")

    rows = []
    u_cost = {(r["technology"], int(r["year"])): lhs_uniform(N_SAMPLES, rng) for _, r in cost.iterrows()}
    u_demand = {int(r["year"]): lhs_uniform(N_SAMPLES, rng) for _, r in demand.iterrows()}

    for sample_id in range(1, N_SAMPLES + 1):
        row = {"sample_id": sample_id}
        for _, r in cost.iterrows():
            tech = str(r["technology"]).lower()
            year = int(r["year"])
            low = float(r["advanced"])
            mode = float(r["moderate"])
            high = float(r["conservative"])
            u = np.array([u_cost[(r["technology"], year)][sample_id - 1]])
            value = triangular_ppf(u, low, mode, high)[0]
            row[f"{tech}_cost_multiplier_{year}"] = value
            row[f"{tech}_cost_shock_{year}"] = value - mode
        for _, r in demand.iterrows():
            year = int(r["year"])
            low = float(r["low"])
            mode = float(r["central"])
            high = float(r["high"])
            u = np.array([u_demand[year][sample_id - 1]])
            growth = triangular_ppf(u, low, mode, high)[0]
            row[f"demand_growth_{year}"] = growth
            row[f"demand_growth_shock_{year}"] = growth - mode
        rows.append(row)

    samples = pd.DataFrame(rows)
    output_path = OUT / "uncertainty_samples_100.csv"
    samples.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"Saved uncertainty samples to: {output_path}")


if __name__ == "__main__":
    main()
