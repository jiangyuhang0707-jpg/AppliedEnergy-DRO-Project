# -*- coding: utf-8 -*-
"""
25_make_final_paper_figures_from_samplewise.py

Publication-ready color figures for the sample-wise MESSAGEix-DRO manuscript.

Input:
    data/full_dro_samplewise_summary.csv  (inside the Overleaf package)
    or 03_results/full_dro_samplewise_solve/full_dro_samplewise_summary.csv
    (inside the full local project)

Output:
    figures/*.pdf and figures/*.png

Design choices:
    - Figures use an Applied Energy-style, high-contrast color palette inspired
      by multi-technology energy-system figures: coal/brown, gas/orange,
      hydro/blue, nuclear/purple, solar/yellow, wind/green.
    - Long rotated y-axis labels are avoided; units are shown as concise
      horizontal annotations inside the plot area and in captions.
    - PDF vector output is produced for manuscript submission.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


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
    raise FileNotFoundError(
        "Could not find full_dro_samplewise_summary.csv in data/ or "
        "03_results/full_dro_samplewise_solve/."
    )

OUTPUT_DIR = PROJECT_DIR / "figures"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Serif",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 10,
    "legend.fontsize": 8.8,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.dpi": 300,
    "savefig.dpi": 600,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

SCENARIO_ORDER = ["Baseline", "EfficiencyOnly", "UncertaintyOnly", "FullDigitalization"]
SCENARIO_LABELS = {
    "Baseline": "Baseline",
    "EfficiencyOnly": "Efficiency only",
    "UncertaintyOnly": "Uncertainty only",
    "FullDigitalization": "Full digitalization",
}
CARBON_ORDER = ["LowCP", "MediumCP", "HighCP"]

# Applied Energy-style color set inspired by the uploaded reference article figures.
SCENARIO_COLORS = {
    "Baseline": "#6b4c3b",             # fossil/baseline brown
    "EfficiencyOnly": "#2c7fb8",       # energy-system blue
    "UncertaintyOnly": "#f0b43c",      # solar/uncertainty yellow-orange
    "FullDigitalization": "#2ca25f",   # transition green
}
MEAN_COLOR = "#6baed6"                  # light blue
P95_COLOR = "#d95f02"                   # burnt orange

GEN_COLORS = {
    "coal": "#6b4c3b",                 # coal brown
    "gas": "#c65a11",                  # gas orange
    "hydro": "#1f78b4",                # hydro blue
    "nuclear": "#7b5ea7",              # nuclear purple
    "solar": "#f2c94c",                # solar yellow
    "wind": "#2ca02c",                 # wind green
}

GRID_COLOR = "#d5dbe0"
EDGE_COLOR = "#333333"


def save_figure(fig, name: str):
    pdf_path = OUTPUT_DIR / f"{name}.pdf"
    png_path = OUTPUT_DIR / f"{name}.png"
    fig.savefig(pdf_path, bbox_inches="tight")
    fig.savefig(png_path, bbox_inches="tight")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")


def load_samplewise_data() -> pd.DataFrame:
    df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    required = [
        "year", "digital_case", "carbon_price_case", "sample_id", "cost_model_unit",
        "co2_emissions_model_unit", "coal", "gas", "hydro", "nuclear", "solar", "wind", "clean_share",
    ]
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
            coal_mean=("coal", "mean"),
            gas_mean=("gas", "mean"),
            hydro_mean=("hydro", "mean"),
            nuclear_mean=("nuclear", "mean"),
            solar_mean=("solar", "mean"),
            wind_mean=("wind", "mean"),
            clean_share_mean=("clean_share", "mean"),
        )
        .reset_index()
    )
    agg = agg.rename(columns={"digital_case": "scenario", "carbon_price_case": "carbon_path"})
    agg["scenario"] = pd.Categorical(agg["scenario"], SCENARIO_ORDER, ordered=True)
    agg["carbon_path"] = pd.Categorical(agg["carbon_path"], CARBON_ORDER, ordered=True)
    return agg.sort_values(["year", "carbon_path", "scenario"]).reset_index(drop=True)


def lowcp_2030(agg):
    return agg[(agg["year"] == 2030) & (agg["carbon_path"] == "LowCP")].sort_values("scenario").copy()


def style_axis(ax):
    ax.grid(axis="y", linestyle="--", color=GRID_COLOR, linewidth=0.7, alpha=0.85)
    ax.set_axisbelow(True)
    ax.spines["left"].set_color("#444444")
    ax.spines["bottom"].set_color("#444444")


def fig1_method_flowchart():
    """Unused backup method diagram retained for reproducibility."""
    fig, ax = plt.subplots(figsize=(7.0, 4.15))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    boxes = [
        ((0.07, 0.66), "Deterministic MESSAGEix model\nChina power sector, 2025--2030", "#d8ecf5"),
        ((0.38, 0.66), "Digitalization scenarios\n$\\eta_{ICT}$ demand efficiency; $\\kappa_{SG}$ uncertainty compression", "#f7d7bf"),
        ((0.69, 0.66), "Uncertainty samples\nRenewable-cost and demand-growth shocks", "#dff2dc"),
        ((0.22, 0.24), "Sample-wise MESSAGEix solves\n12 scenarios $\\times$ 100 samples", "#f7edc1"),
        ((0.56, 0.24), "Robust risk metrics\nmean, p95, max, std", "#eadff2"),
    ]

    w, h = 0.25, 0.16
    for (x, y), text, face in boxes:
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.018,rounding_size=0.018",
            linewidth=0.85,
            edgecolor=EDGE_COLOR,
            facecolor=face,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.4)

    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, linewidth=0.85, color=EDGE_COLOR))

    arrow((0.07 + w, 0.74), (0.38, 0.74))
    arrow((0.38 + w, 0.74), (0.69, 0.74))
    arrow((0.69 + w / 2, 0.66), (0.22 + w / 2, 0.24 + h))
    arrow((0.22 + w, 0.32), (0.56, 0.32))

    save_figure(fig, "fig1_samplewise_messageix_dro_framework")
    plt.close(fig)


def fig2_cost_mean_p95(agg):
    sub = lowcp_2030(agg)
    x = np.arange(len(sub))
    width = 0.36
    fig, ax = plt.subplots(figsize=(6.8, 3.9))
    ax.bar(x - width / 2, sub["cost_mean"] / 1e6, width, label="Mean", color=MEAN_COLOR,
           edgecolor=EDGE_COLOR, linewidth=0.55)
    ax.bar(x + width / 2, sub["cost_p95"] / 1e6, width, label="p95", color=P95_COLOR,
           edgecolor=EDGE_COLOR, linewidth=0.55)
    ax.set_xticks(x)
    ax.set_xticklabels([SCENARIO_LABELS[str(s)] for s in sub["scenario"]], rotation=12, ha="right")
    ax.set_ylabel("")
    ax.text(0.0, 1.03, r"Cost ($10^6$ units)", transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.10), ncol=2, handlelength=1.6)
    style_axis(ax)
    ax.set_ylim(0, max(sub["cost_p95"] / 1e6) * 1.18)
    fig.tight_layout()
    save_figure(fig, "fig2_lowcp_cost_mean_p95_2030")
    plt.close(fig)


def fig3_cost_std(agg):
    sub = lowcp_2030(agg)
    labels = [SCENARIO_LABELS[str(s)] for s in sub["scenario"]]
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    ax.bar(labels, sub["cost_std"], color=[SCENARIO_COLORS[str(s)] for s in sub["scenario"]],
           edgecolor=EDGE_COLOR, linewidth=0.55)
    ax.set_ylabel("")
    ax.text(0.0, 1.03, "Cost standard deviation", transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5)
    ax.tick_params(axis="x", rotation=12)
    style_axis(ax)
    ax.set_ylim(0, max(sub["cost_std"]) * 1.18)
    fig.tight_layout()
    save_figure(fig, "fig3_lowcp_cost_std_2030")
    plt.close(fig)


def fig4_generation_mix(agg):
    sub = lowcp_2030(agg)
    labels = [SCENARIO_LABELS[str(s)] for s in sub["scenario"]]
    gen_cols = [
        ("coal", "coal_mean"),
        ("gas", "gas_mean"),
        ("hydro", "hydro_mean"),
        ("nuclear", "nuclear_mean"),
        ("solar", "solar_mean"),
        ("wind", "wind_mean"),
    ]
    bottom = np.zeros(len(sub))
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    for tech, col in gen_cols:
        vals = sub[col].values
        ax.bar(labels, vals, bottom=bottom, label=tech.capitalize(), color=GEN_COLORS[tech],
               edgecolor="white", linewidth=0.45)
        bottom += vals
    ax.set_ylabel("")
    ax.text(0.0, 1.03, "Generation (TWh)", transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5)
    ax.tick_params(axis="x", rotation=12)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.14), handlelength=1.6)
    style_axis(ax)
    fig.tight_layout()
    save_figure(fig, "fig4_lowcp_generation_mix_2030")
    plt.close(fig)


def fig5_p95_paths(agg):
    sub = agg[agg["year"] == 2030].copy().sort_values(["carbon_path", "scenario"])
    x = np.arange(len(CARBON_ORDER))
    width = 0.18
    fig, ax = plt.subplots(figsize=(7.0, 3.9))
    for i, scenario in enumerate(SCENARIO_ORDER):
        sdata = sub[sub["scenario"] == scenario].sort_values("carbon_path")
        ax.bar(x + (i - 1.5) * width, sdata["cost_p95"].values / 1e6, width,
               label=SCENARIO_LABELS[scenario], color=SCENARIO_COLORS[scenario],
               edgecolor=EDGE_COLOR, linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(CARBON_ORDER)
    ax.set_ylabel("")
    ax.text(0.0, 1.03, r"p95 cost ($10^6$ units)", transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=2, handlelength=1.5)
    style_axis(ax)
    ax.set_ylim(0, max(sub["cost_p95"] / 1e6) * 1.18)
    fig.tight_layout()
    save_figure(fig, "fig5_p95_cost_across_carbon_paths_2030")
    plt.close(fig)


def main():
    raw = load_samplewise_data()
    agg = aggregate(raw)
    fig1_method_flowchart()
    fig2_cost_mean_p95(agg)
    fig3_cost_std(agg)
    fig4_generation_mix(agg)
    fig5_p95_paths(agg)
    print("All figures created successfully.")


if __name__ == "__main__":
    main()
