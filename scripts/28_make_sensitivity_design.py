# -*- coding: utf-8 -*-
"""Create the LowCP one-way sensitivity scenario-design table."""
from pathlib import Path
import pandas as pd


def find_project_root() -> Path:
    here = Path(__file__).resolve()
    if here.parent.name in {"scripts", "02_scripts"}:
        return here.parent.parent
    return Path.cwd().resolve()


ROOT = find_project_root()
OUT = ROOT / "data"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> None:
    rows = []
    rows.extend([
        {"scenario": "Baseline", "carbon_path": "LowCP", "eta_ICT": 1.00, "kappa_SG": 1.00, "group": "main"},
        {"scenario": "Efficiency only", "carbon_path": "LowCP", "eta_ICT": 0.92, "kappa_SG": 1.00, "group": "main"},
        {"scenario": "Uncertainty only", "carbon_path": "LowCP", "eta_ICT": 1.00, "kappa_SG": 0.60, "group": "main"},
        {"scenario": "Full digitalization", "carbon_path": "LowCP", "eta_ICT": 0.92, "kappa_SG": 0.60, "group": "main"},
    ])
    for eta in [1.00, 0.95, 0.92, 0.90]:
        rows.append({"scenario": f"Eta{eta:.2f}_Kappa0.60", "carbon_path": "LowCP", "eta_ICT": eta, "kappa_SG": 0.60, "group": "eta_sensitivity"})
    for kappa in [1.00, 0.80, 0.60, 0.40]:
        rows.append({"scenario": f"Eta0.92_Kappa{kappa:.2f}", "carbon_path": "LowCP", "eta_ICT": 0.92, "kappa_SG": kappa, "group": "kappa_sensitivity"})
    df = pd.DataFrame(rows).drop_duplicates(subset=["scenario", "carbon_path"])
    output = OUT / "sensitivity_scenario_design_lowcp.csv"
    df.to_csv(output, index=False, encoding="utf-8-sig")
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
