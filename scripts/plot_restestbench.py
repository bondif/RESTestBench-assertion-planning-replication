"""Publication forest plot for the quotation-conditioned versus two-stage contrast."""

from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get(
    "RESTESTBENCH_RESULTS_DIR", str(ROOT / "results" / "restestbench-confirmatory")
)).expanduser().resolve()


def main() -> None:
    summary = json.loads((OUT / "paired_analysis.json").read_text(encoding="utf-8"))
    wanted = [
        ("GPT-OSS 120B", "openai/gpt-oss-120b"),
        ("Qwen 3.8 27B", "qwen/qwen3.8-27b"),
        ("Model-stratified average", "model-stratified average"),
    ]
    colors = {
        "GPT-OSS 120B": "#E69F00",
        "Qwen 3.8 27B": "#0072B2",
        "Model-stratified average": "#333333",
    }
    rows = []
    for variant in ("precise", "vague"):
        for label, model in wanted:
            contrast = next(
                x for x in summary["contrasts"]
                if x["variant"] == variant and x["model"] == model
                and x["contrast"].startswith("quote-gated minus two-stage")
            )
            rows.append((variant, label, colors[label], contrast))

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titlesize": 14,
        "axes.labelsize": 12,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.5), sharey=True)
    y_positions = [5, 4, 3, 1.5, 0.5, -0.5]
    labels = [f"{v.title()} — {label}" for v, label, _color, _c in rows]
    for ax, metric, ci_key, title in (
        (axes[0], "mean_all_mutant_score_difference", "mean_all_mutant_score_difference_ci95", "Mutation score"),
        (axes[1], "mean_false_failure_risk_difference", "mean_false_failure_risk_difference_ci95", "Non-pass rate (unmodified)"),
    ):
        ax.axvline(0, color="#555555", linewidth=1, linestyle="--", zorder=0)
        for y, (_variant, label, color, contrast) in zip(y_positions, rows):
            estimate = contrast[metric] * 100
            low, high = (v * 100 for v in contrast[ci_key])
            ax.errorbar(
                estimate, y,
                xerr=[[estimate - low], [high - estimate]],
                fmt="o", markersize=5.5, color=color, ecolor=color,
                capsize=3, linewidth=1.5, markeredgecolor="white",
                markeredgewidth=0.5, zorder=3,
            )
        ax.set_title(title, pad=10, weight="bold")
        ax.set_xlabel("Difference (percentage points)")
        ax.set_xlim(-32, 32)
        ax.set_xticks(range(-30, 31, 10))
        ax.grid(axis="x", color="#D9D9D9", linewidth=0.7, zorder=0)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(y_positions, labels)
    axes[0].invert_yaxis()
    for boundary in (2.25,):
        for ax in axes:
            ax.axhline(boundary, color="#B8B8B8", linewidth=0.8)
    fig.suptitle(
        "Estimated benefit is concentrated in vague requirements",
        fontsize=14, weight="bold", y=0.99,
    )
    fig.text(
        0.5, -0.015,
        "Points are paired means; bars are 95% service-stratified requirement-cluster bootstrap CIs (20,000 resamples).\n"
        "Negative right-panel values mean fewer requirements lacked a passing test on the unmodified service. The substring check rejected no candidates.",
        ha="center", va="top", fontsize=9.5,
    )
    fig.tight_layout(rect=(0, 0.09, 1, 0.94), w_pad=2.2)
    fig_dir = OUT / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_dir / "quote-gate-effect-forest.pdf", bbox_inches="tight")
    fig.savefig(fig_dir / "quote-gate-effect-forest.png", dpi=400, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
