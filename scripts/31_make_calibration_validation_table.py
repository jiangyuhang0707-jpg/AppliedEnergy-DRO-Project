# -*- coding: utf-8 -*-
"""Create the supplementary calibration-validation LaTeX table from data/calibration_2024_capacity.csv."""
from __future__ import annotations
from pathlib import Path
import shutil
import pandas as pd


def find_project_root() -> Path:
    here = Path(__file__).resolve()
    if here.parent.name in {"scripts", "02_scripts"}:
        return here.parent.parent
    return Path.cwd().resolve()


ROOT = find_project_root()
INPUT = ROOT / "data" / "calibration_2024_capacity.csv"
SUPP_TABLES = ROOT / "supplementary_tables"
MAIN_TABLES = ROOT / "tables"
SUPP_TABLES.mkdir(parents=True, exist_ok=True)
MAIN_TABLES.mkdir(parents=True, exist_ok=True)
OUTPUT = SUPP_TABLES / "tableS1_calibration_validation.tex"
OPTIONAL_MAIN_COPY = MAIN_TABLES / "tableS1_calibration_validation.tex"


def validate(df: pd.DataFrame) -> pd.DataFrame:
    required = {"technology", "observed_capacity_gw", "model_start_capacity_gw", "source"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV must contain columns: {sorted(required)}; missing={sorted(missing)}")
    out = df.copy()
    out["observed_capacity_gw"] = pd.to_numeric(out["observed_capacity_gw"], errors="coerce")
    out["model_start_capacity_gw"] = pd.to_numeric(out["model_start_capacity_gw"], errors="coerce")
    bad = out[out[["observed_capacity_gw", "model_start_capacity_gw"]].isna().any(axis=1)]
    if not bad.empty:
        raise ValueError("Calibration CSV contains blank/non-numeric capacity values:\n" + bad.to_string(index=False))
    out["difference_gw"] = out["model_start_capacity_gw"] - out["observed_capacity_gw"]
    out["difference_pct"] = out["difference_gw"] / out["observed_capacity_gw"] * 100
    return out


def build_latex(df: pd.DataFrame) -> str:
    latex = r"""\begin{table}[!htbp]
\centering
\caption{Calibration check for 2024 installed capacity.}
\label{tab:S1_calibration_validation}
\small
\begin{tabular}{lrrrr}
\hline
Technology & Observed capacity (GW) & Model start capacity (GW) & Difference (GW) & Difference (\%) \\
\hline
"""
    for _, r in df.iterrows():
        latex += f"{r['technology']} & {r['observed_capacity_gw']:.2f} & {r['model_start_capacity_gw']:.2f} & {r['difference_gw']:.2f} & {r['difference_pct']:.2f} \\\\n"
    latex += r"""\hline
\end{tabular}
\begin{flushleft}
\footnotesize
Note: Observed capacity values are taken from CEC and NEA 2024 power-sector statistics as recorded in the project input workbook. Model start capacity values are the active MESSAGEix start-capacity lower bounds used for the simplified national model.
\end{flushleft}
\end{table}
"""
    return latex


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(f"Missing calibration CSV: {INPUT}")
    df = validate(pd.read_csv(INPUT, encoding="utf-8-sig"))
    latex = build_latex(df)
    OUTPUT.write_text(latex, encoding="utf-8")
    shutil.copy2(OUTPUT, OPTIONAL_MAIN_COPY)
    print(f"Saved LaTeX table: {OUTPUT}")
    print(f"Copied optional main-table copy: {OPTIONAL_MAIN_COPY}")


if __name__ == "__main__":
    main()
