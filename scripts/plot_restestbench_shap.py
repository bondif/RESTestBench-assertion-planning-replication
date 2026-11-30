"""Plot held-out, grouped SHAP contributions of generation method.

The input is the archived out-of-fold SHAP table. No surrogate is refitted.
SHAP values describe surrogate predictions, not the LLM's reasoning or
causal effects of the generation method.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "results" / "restestbench-shap" / "out_of_fold_predictions_and_shap.csv"
OUTPUT = ROOT.parent / "shap-method-attributions.png"
PREVIEW = ROOT / "results" / "restestbench-shap" / "shap-method-attributions.png"

GROUPS = [
    ("precise", "direct", "Precise: direct", 0),
    ("precise", "two-stage", "Precise: two-stage", 1),
    ("precise", "quote-gated", "Precise: quotation", 2),
    ("vague", "direct", "Vague: direct", 4),
    ("vague", "two-stage", "Vague: two-stage", 5),
    ("vague", "quote-gated", "Vague: quotation", 6),
]
COLORS = {"direct": "#777777", "two-stage": "#0072B2", "quote-gated": "#D55E00"}


def main() -> None:
    data = pd.read_csv(INPUT)
    if len(data) != 2472 or set(data["outcome"]) != {"mutation_score", "nonpass"}:
        raise ValueError("Expected both outcomes for all 1,236 cases")
    if data["shap_method"].isna().any():
        raise ValueError("Missing method attribution")

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.labelsize": 11,
            "axes.titlesize": 12,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "pdf.fonttype": 42,
        }
    )
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.7), sharey=True, layout="constrained")
    specifications = [
        ("mutation_score", "A  Mutation score", "SHAP contribution to predicted score"),
        ("nonpass", "B  Non-pass (unmodified)", "SHAP contribution to predicted probability"),
    ]
    rng = np.random.default_rng(20261028)

    for ax, (outcome, title, xlabel) in zip(axes, specifications):
        subset = data.loc[data["outcome"] == outcome]
        ax.axvline(0, color="#555555", linewidth=0.8, zorder=0)
        for variant, method, _, position in GROUPS:
            values = subset.loc[
                (subset["variant"] == variant) & (subset["method"] == method),
                "shap_method",
            ].to_numpy(float)
            if len(values) != 206:
                raise ValueError(f"Unexpected case count for {outcome}/{variant}/{method}: {len(values)}")
            y = position + rng.uniform(-0.19, 0.19, len(values))
            ax.scatter(values, y, s=4.5, color=COLORS[method], alpha=0.16, edgecolors="none", zorder=1)
            box = ax.boxplot(
                [values],
                positions=[position],
                orientation="horizontal",
                widths=0.35,
                whis=(5, 95),
                showfliers=False,
                patch_artist=True,
                manage_ticks=False,
                medianprops={"color": "#111111", "linewidth": 1.15},
                boxprops={"edgecolor": COLORS[method], "linewidth": 0.9},
                whiskerprops={"color": COLORS[method], "linewidth": 0.8},
                capprops={"color": COLORS[method], "linewidth": 0.8},
                zorder=2,
            )
            box["boxes"][0].set_facecolor("white")
            ax.plot(values.mean(), position, marker="D", markersize=3.2, color="#111111", zorder=3)

        ax.set_title(title, loc="left", fontweight="bold")
        ax.set_xlabel(xlabel)
        ax.set_yticks([group[3] for group in GROUPS], [group[2] for group in GROUPS])
        ax.set_ylim(6.5, -0.5)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="#eeeeee", linewidth=0.5, zorder=-1)

    axes[1].tick_params(axis="y", labelleft=False)
    fig.savefig(OUTPUT, dpi=400, bbox_inches="tight")
    fig.savefig(PREVIEW, dpi=250, bbox_inches="tight")
    plt.close(fig)
    print(OUTPUT)


if __name__ == "__main__":
    main()
