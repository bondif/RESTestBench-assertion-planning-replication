"""Check SHAP rank stability on archived outcomes without new model inference.

Uses the same requirement-grouped folds, features, outcomes, and Tree SHAP
procedure as analyze_restestbench_shap.py. Only forest hyperparameters vary.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

import analyze_restestbench_shap as base


SETTINGS = {
    "baseline": {"n_estimators": 160, "max_depth": 6, "min_samples_leaf": 8},
    "trees_80": {"n_estimators": 80, "max_depth": 6, "min_samples_leaf": 8},
    "trees_320": {"n_estimators": 320, "max_depth": 6, "min_samples_leaf": 8},
    "depth_4": {"n_estimators": 160, "max_depth": 4, "min_samples_leaf": 8},
    "depth_8": {"n_estimators": 160, "max_depth": 8, "min_samples_leaf": 8},
    "leaf_4": {"n_estimators": 160, "max_depth": 6, "min_samples_leaf": 4},
    "leaf_16": {"n_estimators": 160, "max_depth": 6, "min_samples_leaf": 16},
}


def main() -> None:
    data = base.load_data()
    splitter = StratifiedGroupKFold(n_splits=base.N_FOLDS, shuffle=True, random_state=base.SEED)
    splits = list(splitter.split(data[base.FACTORS], data["service"], data["requirement_group"]))
    original_pipeline = base.pipeline
    records = []
    for name, setting in SETTINGS.items():
        def configured_pipeline(kind: str, setting=setting):
            pipe = original_pipeline(kind)
            pipe.set_params(**{f"forest__{key}": value for key, value in setting.items()})
            return pipe

        base.pipeline = configured_pipeline
        for outcome in ("mutation_score", "nonpass"):
            summary, _ = base.run_outcome(data, outcome, splits)
            ranked = sorted(summary["mean_absolute_oof_shap"],
                            key=summary["mean_absolute_oof_shap"].get, reverse=True)
            records.append({
                "setting": name,
                **setting,
                "max_features": 0.8,
                "outcome": outcome,
                **summary["cross_validated_metrics"],
                "rank_order": ">".join(ranked),
                **{f"shap_{key}": value
                   for key, value in summary["mean_absolute_oof_shap"].items()},
            })
        print(f"Completed {name}", flush=True)
    base.pipeline = original_pipeline

    result = pd.DataFrame(records)
    baseline = json.loads((base.OUTPUT / "summary.json").read_text(encoding="utf-8"))
    for outcome in ("mutation_score", "nonpass"):
        original = baseline["outcomes"][outcome]
        row = result[(result.setting == "baseline") & (result.outcome == outcome)].iloc[0]
        for metric, value in original["cross_validated_metrics"].items():
            if not np.isclose(row[metric], value, rtol=0, atol=1e-10):
                raise AssertionError(f"Baseline {outcome} {metric} did not reproduce")
        for factor, value in original["mean_absolute_oof_shap"].items():
            if not np.isclose(row[f"shap_{factor}"], value, rtol=0, atol=1e-10):
                raise AssertionError(f"Baseline {outcome} {factor} SHAP did not reproduce")

    output = base.OUTPUT / "hyperparameter_sensitivity.csv"
    result.to_csv(output, index=False)
    print(result[["setting", "outcome", "r2", "roc_auc", "rank_order"]].to_string(index=False))
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
