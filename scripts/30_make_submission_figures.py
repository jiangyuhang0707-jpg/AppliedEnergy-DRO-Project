from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1] if Path(__file__).resolve().parent.name in {"scripts", "02_scripts"} else Path.cwd().resolve()
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Serif",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "legend.fontsize": 9,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.linewidth": 0.8,
})

SCENARIOS = ["Baseline", "Efficiency only", "Uncertainty only", "Full digitalization"]

def savefig(name: str):
    out = FIG_DIR / name
    plt.tight_layout(pad=0.8)
    plt.savefig(out, bbox_inches="tight")
    plt.close()
    print(f"Saved {out}")

def fig_cost_mean_p95():
    df = pd.DataFrame({
        "Scenario": SCENARIOS,
        "Mean": [1.680, 1.595, 1.658, 1.574],
        "p95": [1.712, 1.624, 1.677, 1.592],
    })

    x = np.arange(len(df))
    width = 0.36

    plt.figure(figsize=(6.3, 3.7))
    plt.bar(x - width/2, df["Mean"], width, label="Mean cost",
            color="#6baed6", edgecolor="#333333", linewidth=0.7)
    plt.bar(x + width/2, df["p95"], width, label="p95 cost",
            color="#d95f02", edgecolor="#333333", linewidth=0.7)

    plt.ylabel(r"System cost ($10^6$ model units)")
    plt.xticks(x, df["Scenario"], rotation=18, ha="right")
    plt.ylim(0, 1.9)
    plt.grid(axis="y", linestyle="--", alpha=0.35)
    plt.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    savefig("fig2_lowcp_cost_mean_p95_2030_static.pdf")

def fig_cost_std():
    values = [21276.7, 19584.1, 12787.7, 11770.4]
    colors = ["#6b4c3b", "#2c7fb8", "#f0b43c", "#2ca25f"]
    hatches = ["", "//", "\\\\", "xx"]

    x = np.arange(len(SCENARIOS))
    plt.figure(figsize=(6.3, 3.5))
    bars = plt.bar(x, values, color=colors, edgecolor="black", linewidth=0.7)
    for b, h in zip(bars, hatches):
        b.set_hatch(h)

    plt.ylabel("Cost standard deviation")
    plt.xticks(x, SCENARIOS, rotation=18, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.35)
    savefig("fig3_lowcp_cost_std_2030_static.pdf")

def fig_generation_mix():
    data = pd.DataFrame({
        "Scenario": SCENARIOS,
        "Coal": [5251.4, 5251.4, 5251.4, 5251.4],
        "Gas": [306.6, 306.6, 306.6, 306.6],
        "Hydro": [1469.0, 1469.0, 1469.0, 1469.0],
        "Nuclear": [570.5, 570.5, 570.5, 570.5],
        "Solar": [1656.0, 1656.0, 1656.0, 1656.0],
        "Wind": [3993.9, 2934.1, 3681.3, 2646.5],
    })

    techs = ["Coal", "Gas", "Hydro", "Nuclear", "Solar", "Wind"]
    colors = ["#6b4c3b", "#c65a11", "#1f78b4", "#7b5ea7", "#f2c94c", "#2ca02c"]
    hatches = ["", "//", "\\\\", "..", "--", "xx"]

    x = np.arange(len(data))
    bottom = np.zeros(len(data))

    plt.figure(figsize=(6.6, 4.0))
    for tech, color, hatch in zip(techs, colors, hatches):
        bars = plt.bar(x, data[tech], bottom=bottom, label=tech,
                       color=color, edgecolor="black", linewidth=0.5)
        for b in bars:
            b.set_hatch(hatch)
        bottom += data[tech].values

    plt.ylabel("Generation (TWh)")
    plt.xticks(x, data["Scenario"], rotation=18, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.30)
    plt.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.22))
    savefig("fig3_lowcp_generation_mix_2030.pdf")

def fig_p95_paths():
    paths = ["LowCP", "MediumCP", "HighCP"]
    values = {
        "Baseline": [1.712, 1.739, 1.777],
        "Efficiency only": [1.624, 1.653, 1.688],
        "Uncertainty only": [1.677, 1.705, 1.739],
        "Full digitalization": [1.592, 1.622, 1.654],
    }

    x = np.arange(len(paths))
    width = 0.20
    colors = ["#6b4c3b", "#2c7fb8", "#f0b43c", "#2ca25f"]
    hatches = ["", "//", "\\\\", "xx"]

    plt.figure(figsize=(6.4, 3.7))
    offsets = [-1.5, -0.5, 0.5, 1.5]

    for idx, (scenario, vals) in enumerate(values.items()):
        bars = plt.bar(x + offsets[idx]*width, vals, width,
                       label=scenario, color=colors[idx],
                       edgecolor="black", linewidth=0.6)
        for b in bars:
            b.set_hatch(hatches[idx])

    plt.ylabel(r"p95 cost ($10^6$ model units)")
    plt.xticks(x, paths)
    plt.ylim(0, 1.95)
    plt.grid(axis="y", linestyle="--", alpha=0.35)
    plt.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.20))
    savefig("fig4_p95_cost_across_paths_2030.pdf")

def main():
    fig_cost_mean_p95()
    fig_cost_std()
    fig_generation_mix()
    fig_p95_paths()

if __name__ == "__main__":
    main()