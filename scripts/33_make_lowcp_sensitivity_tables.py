# -*- coding: utf-8 -*-
"""
33_make_lowcp_sensitivity_tables.py

Create publication-ready sensitivity tables from the LowCP sample-wise
MESSAGEix sensitivity solve results.

Input:
    03_results/sensitivity_lowcp_samplewise_solve/
        sensitivity_lowcp_samplewise_summary.csv

Output:
    03_results/sensitivity_lowcp_tables/
        sensitivity_lowcp_robust_metrics.csv
        sensitivity_lowcp_robust_metrics.xlsx
        tableS2_lowcp_eta_kappa_sensitivity_2030.tex

Also copies the LaTeX table to:
    04_manuscript/supplementary_tables/

Interpretation:
    Panel A varies eta_ICT while keeping kappa_SG = 0.60.
    Panel B varies kappa_SG while keeping eta_ICT = 0.92.
"""

from __future__ import annotations

from pathlib import Path
import shutil
import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1] if Path(__file__).resolve().parent.name in {"scripts", "02_scripts"} else Path.cwd().resolve()

INPUT_CSV = PROJECT_DIR / "data" / "sensitivity_lowcp_samplewise_summary.csv"

OUTPUT_DIR = PROJECT_DIR / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MANUSCRIPT_SUPP_DIR = PROJECT_DIR / "supplementary_tables"
MANUSCRIPT_SUPP_DIR.mkdir(parents=True, exist_ok=True)

OUT_CSV = OUTPUT_DIR / "sensitivity_lowcp_robust_metrics.csv"
OUT_XLSX = OUTPUT_DIR / "sensitivity_lowcp_robust_metrics.xlsx"
OUT_TEX = OUTPUT_DIR / "tableS2_lowcp_eta_kappa_sensitivity_2030.tex"


def load_data() -> pd.DataFrame:
    if not INPUT_CSV.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_CSV}\n"
            "The public package includes data/sensitivity_lowcp_samplewise_summary.csv. If it is missing, rerun scripts/32_run_lowcp_sensitivity_samplewise_solve.py in a full MESSAGEix environment first."
        )

    df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]

    required = {
        "year",
        "sample_id",
        "cost_model_unit",
        "co2_emissions_model_unit",
        "eta_ICT",
        "kappa_SG",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Sensitivity summary missing columns: {missing}")

    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    df["sample_id"] = pd.to_numeric(df["sample_id"], errors="coerce")
    df["eta_ICT"] = pd.to_numeric(df["eta_ICT"], errors="coerce")
    df["kappa_SG"] = pd.to_numeric(df["kappa_SG"], errors="coerce")
    df["cost_model_unit"] = pd.to_numeric(df["cost_model_unit"], errors="coerce")
    df["co2_emissions_model_unit"] = pd.to_numeric(df["co2_emissions_model_unit"], errors="coerce")

    return df


def aggregate(df: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["year", "eta_ICT", "kappa_SG"]
    optional = ["scenario_id", "digital_case", "carbon_price_case", "sensitivity_group"]
    for col in optional:
        if col in df.columns:
            group_cols.append(col)

    agg = (
        df.groupby(group_cols, dropna=False)
        .agg(
            n_samples=("sample_id", "nunique"),
            cost_mean=("cost_model_unit", "mean"),
            cost_p95=("cost_model_unit", lambda x: np.quantile(x.dropna(), 0.95)),
            cost_max=("cost_model_unit", "max"),
            cost_std=("cost_model_unit", "std"),
            co2_mean=("co2_emissions_model_unit", "mean"),
            co2_p95=("co2_emissions_model_unit", lambda x: np.quantile(x.dropna(), 0.95)),
            co2_max=("co2_emissions_model_unit", "max"),
            co2_std=("co2_emissions_model_unit", "std"),
        )
        .reset_index()
    )

    # Keep only 2030 for the paper table, but export all years in CSV/XLSX.
    return agg.sort_values(["year", "eta_ICT", "kappa_SG"]).reset_index(drop=True)


def fmt(x: float, digits: int = 3) -> str:
    if pd.isna(x):
        return ""
    return f"{x:.{digits}f}"


def fmt1(x: float) -> str:
    if pd.isna(x):
        return ""
    return f"{x:.1f}"


def make_panel_rows(df2030: pd.DataFrame) -> tuple[list[list[str]], list[list[str]]]:
    # Panel A: eta sensitivity, kappa fixed at 0.60.
    eta_panel = df2030[np.isclose(df2030["kappa_SG"], 0.60)].copy()
    eta_panel = eta_panel.drop_duplicates(subset=["eta_ICT", "kappa_SG"])
    eta_panel = eta_panel.sort_values("eta_ICT", ascending=False)

    eta_rows = []
    for _, r in eta_panel.iterrows():
        eta_rows.append([
            fmt(r["eta_ICT"], 2),
            fmt(r["kappa_SG"], 2),
            str(int(r["n_samples"])),
            fmt(r["cost_mean"] / 1e6, 3),
            fmt(r["cost_p95"] / 1e6, 3),
            fmt(r["cost_max"] / 1e6, 3),
            fmt1(r["cost_std"]),
        ])

    # Panel B: kappa sensitivity, eta fixed at 0.92.
    kappa_panel = df2030[np.isclose(df2030["eta_ICT"], 0.92)].copy()
    kappa_panel = kappa_panel.drop_duplicates(subset=["eta_ICT", "kappa_SG"])
    kappa_panel = kappa_panel.sort_values("kappa_SG", ascending=False)

    kappa_rows = []
    for _, r in kappa_panel.iterrows():
        kappa_rows.append([
            fmt(r["eta_ICT"], 2),
            fmt(r["kappa_SG"], 2),
            str(int(r["n_samples"])),
            fmt(r["cost_mean"] / 1e6, 3),
            fmt(r["cost_p95"] / 1e6, 3),
            fmt(r["cost_max"] / 1e6, 3),
            fmt1(r["cost_std"]),
        ])

    return eta_rows, kappa_rows


def build_latex_table(eta_rows: list[list[str]], kappa_rows: list[list[str]]) -> str:
    header = r"""\begin{table}[!htbp]
\centering
\caption{One-way sensitivity of robust system-cost metrics under LowCP in 2030.}
\label{tab:S2_lowcp_sensitivity}
\small
\begin{tabular}{rrrrrrr}
\hline
$\eta_{\mathrm{ICT}}$ & $\kappa_{\mathrm{SG}}$ & Samples & Mean cost ($10^6$) & p95 cost ($10^6$) & Max cost ($10^6$) & Cost std. \\
\hline
\multicolumn{7}{l}{Panel A: demand-efficiency sensitivity, $\kappa_{\mathrm{SG}}=0.60$} \\
\hline
"""
    body = ""
    for row in eta_rows:
        body += " & ".join(row) + r" \\" + "\n"

    body += r"""\hline
\multicolumn{7}{l}{Panel B: uncertainty-compression sensitivity, $\eta_{\mathrm{ICT}}=0.92$} \\
\hline
"""
    for row in kappa_rows:
        body += " & ".join(row) + r" \\" + "\n"

    footer = r"""\hline
\end{tabular}
\begin{flushleft}
\footnotesize
Note: Cost values are internally consistent model indicators. Panel A varies the demand-efficiency parameter while holding the uncertainty-compression parameter fixed. Panel B varies the uncertainty-compression parameter while holding the demand-efficiency parameter fixed.
\end{flushleft}
\end{table}
"""
    return header + body + footer


def main() -> None:
    raw = load_data()
    agg = aggregate(raw)

    agg.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    df2030 = agg[agg["year"] == 2030].copy()
    eta_rows, kappa_rows = make_panel_rows(df2030)

    with pd.ExcelWriter(OUT_XLSX, engine="openpyxl") as writer:
        raw.to_excel(writer, sheet_name="raw_sensitivity_samples", index=False)
        agg.to_excel(writer, sheet_name="robust_metrics_all_years", index=False)
        df2030.to_excel(writer, sheet_name="robust_metrics_2030", index=False)
        pd.DataFrame(
            eta_rows,
            columns=["eta_ICT", "kappa_SG", "samples", "mean_cost_1e6", "p95_cost_1e6", "max_cost_1e6", "cost_std"],
        ).to_excel(writer, sheet_name="panel_A_eta", index=False)
        pd.DataFrame(
            kappa_rows,
            columns=["eta_ICT", "kappa_SG", "samples", "mean_cost_1e6", "p95_cost_1e6", "max_cost_1e6", "cost_std"],
        ).to_excel(writer, sheet_name="panel_B_kappa", index=False)

    latex = build_latex_table(eta_rows, kappa_rows)
    OUT_TEX.write_text(latex, encoding="utf-8")

    target = MANUSCRIPT_SUPP_DIR / OUT_TEX.name
    shutil.copy2(OUT_TEX, target)

    print(f"Saved robust metrics CSV: {OUT_CSV}")
    print(f"Saved robust metrics workbook: {OUT_XLSX}")
    print(f"Saved LaTeX table: {OUT_TEX}")
    print(f"Copied LaTeX table to manuscript: {target}")


if __name__ == "__main__":
    main()
