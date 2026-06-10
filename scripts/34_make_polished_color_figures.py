# -*- coding: utf-8 -*-
"""
34_make_polished_color_figures.py

Regenerate polished, publication-ready color figures for the Applied Energy
MESSAGEix-DRO manuscript. The palette is inspired by energy-system figures in
Applied Energy papers: muted fossil colors, clean renewable colors, white space,
and publication-safe contrast.
"""
from pathlib import Path
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

PROJECT = Path(__file__).resolve().parents[1]
FIG_DIR = PROJECT / "figures"
DATA_DIR = PROJECT / "data"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ---------- Global style ----------
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.0,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.0,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.2,
    "axes.linewidth": 0.8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.bbox": "tight",
})

PALETTE = {
    "baseline": "#6E5A4A",       # warm brown
    "efficiency": "#3A7CA5",     # energy blue
    "uncertainty": "#D99B2B",    # muted amber
    "full": "#2F8F63",           # robust green
    "mean": "#3A7CA5",           # blue
    "p95": "#E07A2D",            # orange
    "coal": "#6B4C3B",
    "gas": "#C96B1E",
    "hydro": "#4A90C2",
    "nuclear": "#7B5EA7",
    "solar": "#E9BF3E",
    "wind": "#4D9C62",
    "grid": "#E8E8E8",
    "text": "#222222",
    "muted": "#6C757D",
    "panel": "#F7F8FA",
    "stage1": "#EAF2F8",
    "stage2": "#F8EFE7",
    "stage3": "#EAF5EF",
    "accent": "#2F6F8F",
}

SCENARIO_ORDER = ["Baseline", "EfficiencyOnly", "UncertaintyOnly", "FullDigitalization"]
SCENARIO_LABELS = {
    "Baseline": "Baseline",
    "EfficiencyOnly": "Efficiency\nonly",
    "UncertaintyOnly": "Uncertainty\nonly",
    "FullDigitalization": "Full\ndigitalization",
}
SCENARIO_COLORS = {
    "Baseline": PALETTE["baseline"],
    "EfficiencyOnly": PALETTE["efficiency"],
    "UncertaintyOnly": PALETTE["uncertainty"],
    "FullDigitalization": PALETTE["full"],
}
TECH_ORDER = ["coal", "gas", "hydro", "nuclear", "solar", "wind"]
TECH_LABELS = {"coal": "Coal", "gas": "Gas", "hydro": "Hydro", "nuclear": "Nuclear", "solar": "Solar", "wind": "Wind"}
TECH_COLORS = {"coal": PALETTE["coal"], "gas": PALETTE["gas"], "hydro": PALETTE["hydro"], "nuclear": PALETTE["nuclear"], "solar": PALETTE["solar"], "wind": PALETTE["wind"]}
CARBON_ORDER = ["LowCP", "MediumCP", "HighCP"]
CARBON_LABELS = ["LowCP", "MediumCP", "HighCP"]


def prepare_metrics():
    df = pd.read_csv(DATA_DIR / "full_dro_samplewise_summary.csv")
    group = ["year", "digital_case", "carbon_price_case"]
    agg = (df.groupby(group)
           .agg(n_samples=("sample_id", "nunique"),
                cost_mean=("cost_model_unit", "mean"),
                cost_p95=("cost_model_unit", lambda x: np.quantile(x, 0.95)),
                cost_max=("cost_model_unit", "max"),
                cost_std=("cost_model_unit", "std"),
                co2_mean=("co2_emissions_model_unit", "mean"),
                coal=("coal", "mean"), gas=("gas", "mean"), hydro=("hydro", "mean"),
                nuclear=("nuclear", "mean"), solar=("solar", "mean"), wind=("wind", "mean"),
                clean_share=("clean_share", "mean"))
           .reset_index())
    return agg


def despine(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#C8C8C8")
    ax.spines["bottom"].set_color("#C8C8C8")
    ax.tick_params(colors="#333333", width=0.6, length=3)
    ax.grid(axis="y", color=PALETTE["grid"], linewidth=0.8, zorder=0)


def annotate_bars(ax, bars, fmt="{:.3f}", ypad=0.015, color="#333333", fontsize=8):
    ylim = ax.get_ylim()
    dy = (ylim[1] - ylim[0]) * ypad
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + dy, fmt.format(h), ha="center", va="bottom", fontsize=fontsize, color=color)


def savefig(fig, stem, dpi=400):
    fig.savefig(FIG_DIR / f"{stem}.pdf")
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=dpi)
    plt.close(fig)


def fig_cost_mean_p95(agg):
    sub = agg[(agg.year == 2030) & (agg.carbon_price_case == "LowCP")].copy()
    sub["digital_case"] = pd.Categorical(sub["digital_case"], SCENARIO_ORDER, ordered=True)
    sub = sub.sort_values("digital_case")
    x = np.arange(len(sub))
    width = 0.34
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    mean = sub["cost_mean"].values / 1e6
    p95 = sub["cost_p95"].values / 1e6
    b1 = ax.bar(x - width/2, mean, width, label="Mean", color=PALETTE["mean"], alpha=0.92, edgecolor="white", linewidth=0.8, zorder=3)
    b2 = ax.bar(x + width/2, p95, width, label="p95", color=PALETTE["p95"], alpha=0.92, edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels([SCENARIO_LABELS[s] for s in sub.digital_case])
    ax.set_ylabel("System-cost indicator (10$^6$ units)")
    ax.set_ylim(0, 2.0)
    despine(ax)
    ax.legend(ncols=2, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.08), handlelength=1.2)
    annotate_bars(ax, b1, "{:.3f}", ypad=0.01, fontsize=7.5)
    annotate_bars(ax, b2, "{:.3f}", ypad=0.01, fontsize=7.5)
    ax.text(0.01, 0.96, "LowCP, 2030", transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=PALETTE["muted"])
    fig.tight_layout(pad=0.5)
    savefig(fig, "fig2_lowcp_cost_mean_p95_2030")


def fig_cost_std(agg):
    sub = agg[(agg.year == 2030) & (agg.carbon_price_case == "LowCP")].copy()
    sub["digital_case"] = pd.Categorical(sub["digital_case"], SCENARIO_ORDER, ordered=True)
    sub = sub.sort_values("digital_case")
    vals = sub["cost_std"].values
    labels = [SCENARIO_LABELS[s].replace("\n", " ") for s in sub.digital_case]
    colors = [SCENARIO_COLORS[s] for s in sub.digital_case]
    fig, ax = plt.subplots(figsize=(5.9, 3.55))
    y = np.arange(len(sub))
    bars = ax.barh(y, vals, height=0.56, color=colors, alpha=0.92, edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("Cost standard deviation")
    ax.set_xlim(0, max(vals) * 1.22)
    ax.grid(axis="x", color=PALETTE["grid"], linewidth=0.8, zorder=0)
    ax.grid(axis="y", visible=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#C8C8C8")
    ax.tick_params(axis="y", length=0, colors="#333333")
    ax.tick_params(axis="x", colors="#333333")
    for b, v in zip(bars, vals):
        ax.text(v + max(vals)*0.025, b.get_y() + b.get_height()/2, f"{v:,.0f}", va="center", ha="left", fontsize=8, color="#333333")
    ax.text(0.01, 0.98, "LowCP, 2030", transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=PALETTE["muted"])
    fig.tight_layout(pad=0.4)
    savefig(fig, "fig3_lowcp_cost_std_2030")


def fig_generation_mix(agg):
    sub = agg[(agg.year == 2030) & (agg.carbon_price_case == "LowCP")].copy()
    sub["digital_case"] = pd.Categorical(sub["digital_case"], SCENARIO_ORDER, ordered=True)
    sub = sub.sort_values("digital_case")
    labels = [SCENARIO_LABELS[s].replace("\n", " ") for s in sub.digital_case]
    x = np.arange(len(sub))
    fig, ax = plt.subplots(figsize=(7.0, 4.15))
    bottom = np.zeros(len(sub))
    for tech in TECH_ORDER:
        vals = sub[tech].values
        ax.bar(x, vals, bottom=bottom, width=0.62, color=TECH_COLORS[tech], edgecolor="white", linewidth=0.65, label=TECH_LABELS[tech], zorder=3)
        bottom += vals
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=0)
    ax.set_ylabel("Generation (TWh)")
    ax.set_ylim(0, bottom.max() * 1.13)
    despine(ax)
    handles, labs = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labs[::-1], frameon=False, ncols=3, loc="upper center", bbox_to_anchor=(0.5, 1.16), columnspacing=1.2, handlelength=1.0)
    ax.text(0.01, 0.96, "LowCP, 2030", transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=PALETTE["muted"])
    # Add subtle note to emphasize fossil block visually
    fossil = sub["coal"].values + sub["gas"].values
    for i, f in enumerate(fossil):
        ax.plot([i-0.31, i+0.31], [f, f], color="white", linewidth=1.1, zorder=4)
    fig.tight_layout(pad=0.55)
    savefig(fig, "fig4_lowcp_generation_mix_2030")


def fig_p95_carbon_paths(agg):
    sub = agg[(agg.year == 2030)].copy()
    fig, ax = plt.subplots(figsize=(6.7, 3.95))
    x = np.arange(len(CARBON_ORDER))
    offsets = np.linspace(-0.27, 0.27, len(SCENARIO_ORDER))
    width = 0.17
    for off, scen in zip(offsets, SCENARIO_ORDER):
        vals = []
        for cp in CARBON_ORDER:
            row = sub[(sub.digital_case == scen) & (sub.carbon_price_case == cp)]
            vals.append(float(row.cost_p95.iloc[0]) / 1e6)
        ax.bar(x + off, vals, width, label=SCENARIO_LABELS[scen].replace("\n", " "), color=SCENARIO_COLORS[scen], alpha=0.92, edgecolor="white", linewidth=0.7, zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(CARBON_LABELS)
    ax.set_ylabel("p95 system-cost indicator (10$^6$ units)")
    ax.set_ylim(0, 2.0)
    despine(ax)
    ax.legend(frameon=False, ncols=4, loc="upper center", bbox_to_anchor=(0.5, 1.15), columnspacing=1.0, handlelength=1.0)
    ax.text(0.01, 0.96, "2030", transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=PALETTE["muted"])
    fig.tight_layout(pad=0.5)
    savefig(fig, "fig5_p95_cost_across_carbon_paths_2030")


def rounded_box(ax, x, y, w, h, text, fc, ec="#9AA4AE", fontsize=8.0, weight="regular", text_color="#1F2D3D"):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.025", fc=fc, ec=ec, lw=0.9)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fontsize, color=text_color, weight=weight, linespacing=1.25)
    return box


def arrow(ax, x1, y1, x2, y2, color="#687785", lw=1.2, rad=0.0):
    arr = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=10, lw=lw, color=color,
                          shrinkA=4, shrinkB=4, connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(arr)
    return arr


def make_workflow():
    fig, ax = plt.subplots(figsize=(10.2, 7.05))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    # Page title
    ax.text(0.5, 0.965, "Sample-wise MESSAGEix-DRO wrapper", ha="center", va="center", fontsize=15, weight="bold", color="#1F2D3D")
    ax.text(0.5, 0.935, "Robust cost-risk assessment of China's power-system transition under digitalization", ha="center", va="center", fontsize=9.5, color=PALETTE["muted"])

    stages = [
        (0.035, 0.665, 0.93, 0.225, PALETTE["stage1"], "Stage 1. Model inputs and scenario construction"),
        (0.035, 0.365, 0.93, 0.235, PALETTE["stage2"], "Stage 2. Sample-wise MESSAGEix-DRO wrapper"),
        (0.035, 0.095, 0.93, 0.205, PALETTE["stage3"], "Stage 3. Risk interpretation and planning implications"),
    ]
    for x, y, w, h, fc, label in stages:
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.018,rounding_size=0.035", fc=fc, ec="#A7B0B8", lw=1.0, linestyle="--")
        ax.add_patch(patch)
        ax.text(x + 0.018, y + h - 0.025, label, ha="left", va="center", fontsize=9.2, weight="bold", color="#22313F")

    # Stage 1 boxes
    x0s = [0.075, 0.305, 0.535, 0.765]
    y1, w, h = 0.705, 0.18, 0.115
    b_data = rounded_box(ax, x0s[0], y1, w, h, "Public data &\ncalibration\nNEA/CEC; Yearbook\nIRENA; NREL ATB", "#FFFFFF", "#9DB4C8", 7.5, "bold")
    b_core = rounded_box(ax, x0s[1], y1, w, h, "MESSAGEix model\nChina power sector\n2025-2030\n6 technologies", "#FFFFFF", "#9DB4C8", 7.5, "bold")
    b_scen = rounded_box(ax, x0s[2], y1, w, h, "Scenario design\n4 digitalization cases\n3 carbon-price paths\n$\\eta_{ICT}$ and $\\kappa_{SG}$", "#FFFFFF", "#9DB4C8", 7.5, "bold")
    b_unc = rounded_box(ax, x0s[3], y1, w, h, "Uncertainty samples\nrenewable costs\ndemand growth\nLHS sampling", "#FFFFFF", "#9DB4C8", 7.5, "bold")
    for i in range(3):
        arrow(ax, x0s[i] + w, y1 + h/2, x0s[i+1], y1 + h/2, color="#7D8C99")
    rounded_box(ax, 0.18, 0.668, 0.64, 0.04, "Common calibrated input layer and shared uncertainty samples enable comparable scenario evaluation", "#DDECF7", "#9DB4C8", 7.5, "bold", "#25465E")

    # Stage 2 boxes
    y2, w2, h2 = 0.438, 0.18, 0.095
    xs2 = [0.09, 0.325, 0.56, 0.795]
    rounded_box(ax, xs2[0], y2, w2, h2, "Scenario-sample\nmatrix\n12 x 100", "#FFFFFF", "#D2A679", 7.5, "bold")
    rounded_box(ax, xs2[1], y2, w2, h2, "Repeated solve\nloop\nupdate inputs\nsolve MESSAGEix", "#FFFFFF", "#D2A679", 7.5, "bold")
    rounded_box(ax, xs2[2], y2, w2, h2, "Sample-wise\noutputs\ncost, mix, CO$_2$", "#FFFFFF", "#D2A679", 7.5, "bold")
    rounded_box(ax, xs2[3], y2, w2, h2, "Robust risk\nmetrics\nmean, p95, max, std", "#FFFFFF", "#D2A679", 7.5, "bold")
    for i in range(3):
        arrow(ax, xs2[i]+w2, y2+h2/2, xs2[i+1], y2+h2/2, color="#8A7A6F")
    rounded_box(ax, 0.29, 0.372, 0.42, 0.045, "Sensitivity and calibration checks (Supplementary Tables S1-S2)", "#FFF4E8", "#D2A679", 7.6, "bold", "#5A4024")
    # Clean vertical transition from the calibrated input layer to the sample-wise matrix
    arrow(ax, 0.50, 0.668, xs2[0]+w2/2, y2+h2, color="#7D8C99", rad=0.0)

    # Stage 3 boxes
    y3, w3, h3 = 0.155, 0.25, 0.085
    xs3 = [0.075, 0.375, 0.675]
    rounded_box(ax, xs3[0], y3, w3, h3, "Cost-risk reduction\nFull digitalization lowers\nmean, p95, max, and std", "#FFFFFF", "#95BCA3", 7.5, "bold")
    rounded_box(ax, xs3[1], y3, w3, h3, "Channel separation\n$\\eta_{ICT}$ shifts cost level\n$\\kappa_{SG}$ compresses risk", "#FFFFFF", "#95BCA3", 7.5, "bold")
    rounded_box(ax, xs3[2], y3, w3, h3, "CO$_2$ persistence\nfossil block remains stable\nwind absorbs adjustments", "#FFFFFF", "#95BCA3", 7.5, "bold")
    # One clean transition from robust metrics to the interpretation layer
    arrow(ax, xs2[3]+w2/2, y2, xs3[1]+w3/2, y3+h3, color="#7B8B7F", rad=0.0)
    arrow(ax, xs3[0]+w3, y3+h3/2, xs3[1], y3+h3/2, color="#7B8B7F")
    arrow(ax, xs3[1]+w3, y3+h3/2, xs3[2], y3+h3/2, color="#7B8B7F")
    rounded_box(ax, 0.20, 0.108, 0.60, 0.035, "Risk-aware planning: separate cost robustness from emission response", "#DDEFE4", "#95BCA3", 8.0, "bold", "#244D38")
    ax.text(0.5, 0.055, "Notes: DRO = distributionally robust optimization; LowCP = low carbon-price pathway; p95 = empirical 95th percentile.", ha="center", va="center", fontsize=7.4, color=PALETTE["muted"])
    fig.tight_layout(pad=0.2)
    fig.savefig(FIG_DIR / "messageix_dro_workflow_refined.pdf")
    fig.savefig(FIG_DIR / "messageix_dro_workflow_refined.png", dpi=400)
    plt.close(fig)


def main():
    agg = prepare_metrics()
    make_workflow()
    fig_cost_mean_p95(agg)
    fig_cost_std(agg)
    fig_generation_mix(agg)
    fig_p95_carbon_paths(agg)
    print(f"Polished figures written to: {FIG_DIR}")


if __name__ == "__main__":
    main()
