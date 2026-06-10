# -*- coding: utf-8 -*-
"""
26_make_final_paper_tables_from_samplewise.py

Create LaTeX-ready tables from final 100-sample sample-wise MESSAGEix-DRO outputs.
The script generates tables both for the Overleaf-ready package and for the full local project.
"""
from pathlib import Path
import shutil
import numpy as np
import pandas as pd


def find_project_dir() -> Path:
    here = Path(__file__).resolve()
    if here.parent.name == "scripts":
        return here.parent.parent
    if here.parent.name == "02_scripts":
        return here.parent.parent
    return Path.cwd().resolve()

PROJECT_DIR = find_project_dir()
CANDIDATE_INPUTS = [
    PROJECT_DIR / "data" / "full_dro_samplewise_summary.csv",
    PROJECT_DIR / "03_results" / "full_dro_samplewise_solve" / "full_dro_samplewise_summary.csv",
]
INPUT_CSV = next((p for p in CANDIDATE_INPUTS if p.exists()), None)
if INPUT_CSV is None:
    raise FileNotFoundError("Could not find full_dro_samplewise_summary.csv in data/ or 03_results/full_dro_samplewise_solve/.")

OUTPUT_DIR = PROJECT_DIR / "03_results" / "final_paper_tables_samplewise"
PACKAGE_TABLE_DIR = PROJECT_DIR / "tables"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PACKAGE_TABLE_DIR.mkdir(parents=True, exist_ok=True)

SCENARIO_ORDER = ["Baseline", "EfficiencyOnly", "UncertaintyOnly", "FullDigitalization"]
SCENARIO_LABELS = {
    "Baseline": "Baseline",
    "EfficiencyOnly": "Efficiency only",
    "UncertaintyOnly": "Uncertainty only",
    "FullDigitalization": "Full digitalization",
}
CARBON_ORDER = ["LowCP", "MediumCP", "HighCP"]


def load_data() -> pd.DataFrame:
    df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    required = ["year", "digital_case", "carbon_price_case", "sample_id", "cost_model_unit", "co2_emissions_model_unit", "coal", "gas", "hydro", "nuclear", "solar", "wind", "clean_share"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError("Missing required columns: " + ", ".join(missing))
    return df


def aggregate(df: pd.DataFrame) -> pd.DataFrame:
    agg = (
        df.groupby(["year", "digital_case", "carbon_price_case"])
        .agg(
            n_samples=("sample_id", "nunique"),
            cost_mean=("cost_model_unit", "mean"),
            cost_p95=("cost_model_unit", lambda x: np.quantile(x, 0.95)),
            cost_max=("cost_model_unit", "max"),
            cost_std=("cost_model_unit", "std"),
            co2_mean=("co2_emissions_model_unit", "mean"),
            co2_p95=("co2_emissions_model_unit", lambda x: np.quantile(x, 0.95)),
            co2_max=("co2_emissions_model_unit", "max"),
            co2_std=("co2_emissions_model_unit", "std"),
            coal=("coal", "mean"),
            gas=("gas", "mean"),
            hydro=("hydro", "mean"),
            nuclear=("nuclear", "mean"),
            solar=("solar", "mean"),
            wind=("wind", "mean"),
            clean_share=("clean_share", "mean"),
        )
        .reset_index()
        .rename(columns={"digital_case": "scenario", "carbon_price_case": "carbon_path"})
    )
    agg["scenario"] = pd.Categorical(agg["scenario"], SCENARIO_ORDER, ordered=True)
    agg["carbon_path"] = pd.Categorical(agg["carbon_path"], CARBON_ORDER, ordered=True)
    return agg.sort_values(["year", "carbon_path", "scenario"]).reset_index(drop=True)


def fmt(x, digits=1):
    return "" if pd.isna(x) else f"{x:.{digits}f}"


def save_latex_table(df: pd.DataFrame, filename: str, caption: str, label: str) -> Path:
    path = OUTPUT_DIR / filename
    latex = df.to_latex(index=False, escape=False, column_format="l" + "r" * (len(df.columns)-1), caption=caption, label=label, longtable=False)
    latex = latex.replace(r"\begin{table}", r"\begin{table}[H]")
    latex = latex.replace(r"\toprule", r"\toprule")
    path.write_text(latex, encoding="utf-8")
    shutil.copy2(path, PACKAGE_TABLE_DIR / path.name)
    print(f"Saved and copied: {path.name}")
    return path


def table1_scenario_design():
    df = pd.DataFrame([
        ["Baseline", "1.00", "1.00", "Reference case", "No demand-efficiency or uncertainty-compression effect"],
        ["Efficiency only", "0.92", "1.00", "Demand scaling", r"8\% lower effective electricity demand"],
        ["Uncertainty only", "1.00", "0.60", "Shock scaling", r"40\% compression of renewable-cost and demand-growth shocks"],
        ["Full digitalization", "0.92", "0.60", "Combined channel", "Demand efficiency plus uncertainty compression"],
    ], columns=["Scenario", r"$\eta_{\mathrm{ICT}}$", r"$\kappa_{\mathrm{SG}}$", "Model role", "Interpretation"])
    path = OUTPUT_DIR / "table1_scenario_design.tex"
    latex = r"""\begin{table}[H]
\centering
\caption{Digitalization scenario design and parameter interpretation.}
\label{tab:scenario_design}
\small
\begin{adjustbox}{max width=\textwidth}
\begin{tabular}{lllll}
\toprule
Scenario & $\eta_{\mathrm{ICT}}$ & $\kappa_{\mathrm{SG}}$ & Model role & Interpretation \\
\midrule
Baseline & 1.00 & 1.00 & Reference case & No demand-efficiency or uncertainty-compression effect \\
Efficiency only & 0.92 & 1.00 & Demand scaling & 8\% lower effective electricity demand \\
Uncertainty only & 1.00 & 0.60 & Shock scaling & 40\% compression of renewable-cost and demand-growth shocks \\
Full digitalization & 0.92 & 0.60 & Combined channel & Demand efficiency plus uncertainty compression \\
\bottomrule
\end{tabular}
\end{adjustbox}
\begin{flushleft}
\footnotesize
Note: $\eta_{\mathrm{ICT}}$ scales effective electricity demand, while $\kappa_{\mathrm{SG}}$ scales the magnitude of renewable-cost and demand-growth shocks. These values are stylized scenario parameters rather than econometrically estimated causal effects.
\end{flushleft}
\end{table}
"""
    path.write_text(latex, encoding="utf-8")
    shutil.copy2(path, PACKAGE_TABLE_DIR / path.name)
    return df


def table2_robust_cost(agg):
    sub = agg[(agg.year == 2030) & (agg.carbon_path == "LowCP")]
    rows = []
    for _, r in sub.iterrows():
        rows.append([SCENARIO_LABELS[str(r.scenario)], int(r.n_samples), fmt(r.cost_mean/1e6,3), fmt(r.cost_p95/1e6,3), fmt(r.cost_max/1e6,3), fmt(r.cost_std,1)])
    df = pd.DataFrame(rows, columns=["Scenario", "Samples", r"Mean cost ($10^6$)", r"p95 cost ($10^6$)", r"Max cost ($10^6$)", "Cost std."])
    save_latex_table(df, "table2_lowcp_2030_robust_cost_metrics.tex", "Robust system-cost metrics under LowCP in 2030.", "tab:lowcp_robust_cost")
    return df


def table3_improvement(agg):
    sub = agg[(agg.year == 2030) & (agg.carbon_path == "LowCP")]
    base = sub[sub.scenario == "Baseline"].iloc[0]
    rows = []
    for _, r in sub.iterrows():
        sc = str(r.scenario)
        if sc == "Baseline":
            continue
        rows.append([SCENARIO_LABELS[sc], fmt((r.cost_mean/base.cost_mean-1)*100,2), fmt((r.cost_p95/base.cost_p95-1)*100,2), fmt((r.cost_max/base.cost_max-1)*100,2), fmt((r.cost_std/base.cost_std-1)*100,2)])
    df = pd.DataFrame(rows, columns=["Scenario", r"Mean cost change (\%)", r"p95 cost change (\%)", r"Max cost change (\%)", r"Cost std. change (\%)"])
    save_latex_table(df, "table3_lowcp_2030_cost_improvement.tex", "Cost-risk improvement relative to Baseline under LowCP in 2030.", "tab:cost_improvement")
    return df


def table4_generation(agg):
    sub = agg[(agg.year == 2030) & (agg.carbon_path == "LowCP")]
    rows = []
    for _, r in sub.iterrows():
        rows.append([SCENARIO_LABELS[str(r.scenario)], fmt(r.coal), fmt(r.gas), fmt(r.hydro), fmt(r.nuclear), fmt(r.solar), fmt(r.wind), fmt(r.clean_share*100)])
    df = pd.DataFrame(rows, columns=["Scenario", "Coal", "Gas", "Hydro", "Nuclear", "Solar", "Wind", r"Clean share (\%)"])
    save_latex_table(df, "table4_lowcp_2030_generation_mix.tex", "Generation mix under LowCP in 2030.", "tab:generation_mix")
    return df


def tableS1_co2(agg):
    sub = agg[(agg.year == 2030) & (agg.carbon_path == "LowCP")]
    rows = []
    for _, r in sub.iterrows():
        rows.append([SCENARIO_LABELS[str(r.scenario)], fmt(r.co2_mean,2), fmt(r.co2_p95,2), fmt(r.co2_max,2), fmt(r.co2_std,4)])
    df = pd.DataFrame(rows, columns=["Scenario", r"Mean CO$_2$", r"p95 CO$_2$", r"Max CO$_2$", r"CO$_2$ std."])
    save_latex_table(df, "tableS1_lowcp_2030_co2_persistence.tex", r"CO$_2$ persistence under LowCP in 2030.", "tab:co2_persistence")
    return df


def export_excel(tables):
    out = OUTPUT_DIR / "final_paper_tables_100samples.xlsx"
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        for name, df in tables.items():
            df.to_excel(writer, sheet_name=name[:31], index=False)
    print(f"Saved: {out}")


def main():
    raw = load_data()
    agg = aggregate(raw)
    tables = {
        "scenario_design": table1_scenario_design(),
        "robust_cost_lowcp_2030": table2_robust_cost(agg),
        "cost_improvement_lowcp": table3_improvement(agg),
        "generation_mix_lowcp": table4_generation(agg),
        "co2_persistence_S1": tableS1_co2(agg),
    }
    export_excel(tables)
    print("All final paper tables created successfully.")

if __name__ == "__main__":
    main()
