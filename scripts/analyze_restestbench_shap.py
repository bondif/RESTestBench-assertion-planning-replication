"""Post hoc SHAP audit of a local surrogate fitted to saved RESTestBench scores.

This script makes no LLM or benchmark-execution calls. SHAP values explain the
surrogate's out-of-fold predictions, not the LLMs or causal effects of methods.
"""

from __future__ import annotations

import json
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import shap
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import brier_score_loss, mean_absolute_error, r2_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results" / "restestbench-confirmatory" / "requirement_scores.csv"
EXPLANATIONS = ROOT / "results" / "restestbench-xai" / "explanation_cases.csv"
OUTPUT = ROOT / "results" / "restestbench-shap"
SEED = 20261028
N_FOLDS = 5
FACTORS = ["method", "model", "variant", "service", "requirement_chars"]
CATEGORIES = {
    "method": ["direct", "two-stage", "quote-gated"],
    "model": ["openai/gpt-oss-120b", "qwen/qwen3.8-27b"],
    "variant": ["precise", "vague"],
    "service": ["fastapi", "nestjs-realworld", "todoapp"],
}


def load_data() -> pd.DataFrame:
    scores = pd.read_csv(SOURCE)
    explanation = pd.read_csv(EXPLANATIONS)
    id_cols = ["variant", "service", "requirement_id"]
    lengths = explanation[id_cols + ["requirement_chars"]].drop_duplicates()
    if lengths.duplicated(id_cols).any():
        raise ValueError("Requirement length differs across model endpoints")
    data = scores.merge(lengths, on=id_cols, how="left", validate="many_to_one")
    if len(data) != 1236 or data["requirement_chars"].isna().any():
        raise ValueError("Expected 1,236 complete score rows with requirement lengths")
    if data.duplicated(["model", "method", "variant", "service", "requirement_id"]).any():
        raise ValueError("Duplicate condition-level score row")
    data["nonpass"] = ~data["passes_on_valid"].astype(str).str.lower().eq("true")
    data["requirement_group"] = data["service"] + ":" + data["requirement_id"].astype(str)
    if data["requirement_group"].nunique() != 103:
        raise ValueError("Expected 103 independent requirement groups")
    for factor, categories in CATEGORIES.items():
        unknown = set(data[factor]) - set(categories)
        if unknown:
            raise ValueError(f"Unexpected {factor} level(s): {unknown}")
    return data.sort_values(["service", "requirement_id", "variant", "model", "method"]).reset_index(drop=True)


def pipeline(kind: str) -> Pipeline:
    transforms = [
        (
            factor,
            OneHotEncoder(categories=[categories], handle_unknown="ignore", sparse_output=False),
            [factor],
        )
        for factor, categories in CATEGORIES.items()
    ]
    transforms.append(("requirement_chars", "passthrough", ["requirement_chars"]))
    preprocessor = ColumnTransformer(transforms, verbose_feature_names_out=False)
    forest_type = RandomForestRegressor if kind == "mutation_score" else RandomForestClassifier
    model = forest_type(
        n_estimators=160,
        max_depth=6,
        min_samples_leaf=8,
        max_features=0.8,
        random_state=SEED,
        n_jobs=1,
    )
    return Pipeline([("preprocessor", preprocessor), ("forest", model)])


def run_outcome(data: pd.DataFrame, kind: str, splits: list[tuple[np.ndarray, np.ndarray]]) -> tuple[dict, pd.DataFrame]:
    target = data["all_mutant_score_fraction"].to_numpy(float) if kind == "mutation_score" else data["nonpass"].to_numpy(int)
    design = data[FACTORS]
    predictions = np.empty(len(data), dtype=float)
    baselines = np.empty(len(data), dtype=float)
    shap_rows: list[pd.DataFrame] = []
    for fold, (train, test) in enumerate(splits, start=1):
        fitted = pipeline(kind).fit(design.iloc[train], target[train])
        predicted = (
            fitted.predict(design.iloc[test])
            if kind == "mutation_score"
            else fitted.predict_proba(design.iloc[test])[:, 1]
        )
        predictions[test] = predicted
        baselines[test] = float(target[train].mean())

        encoded = fitted.named_steps["preprocessor"].transform(design.iloc[test])
        names = fitted.named_steps["preprocessor"].get_feature_names_out().tolist()
        explainer = shap.TreeExplainer(fitted.named_steps["forest"], feature_perturbation="tree_path_dependent")
        values = np.asarray(explainer.shap_values(encoded))
        expected = np.asarray(explainer.expected_value)
        if kind == "nonpass":
            values = values[:, :, 1]
            expected = expected[1]
        expected_scalar = float(np.asarray(expected).reshape(-1)[0])
        reconstructed = values.sum(axis=1) + expected_scalar
        if not np.allclose(reconstructed, predicted, atol=1e-7):
            raise ValueError(f"SHAP additivity failed in {kind} fold {fold}")
        grouped = {}
        for factor in FACTORS:
            if factor == "requirement_chars":
                indexes = [names.index("requirement_chars")]
            else:
                indexes = [i for i, name in enumerate(names) if name.startswith(factor + "_")]
            if not indexes:
                raise ValueError(f"No transformed columns for {factor}")
            grouped[f"shap_{factor}"] = values[:, indexes].sum(axis=1)
        shap_rows.append(
            pd.DataFrame(
                {
                    "row_index": test,
                    "fold": fold,
                    "shap_base_value": expected_scalar,
                    **grouped,
                }
            )
        )

    attribution = pd.concat(shap_rows, ignore_index=True).set_index("row_index").sort_index()
    if len(attribution) != len(data) or not attribution.index.is_unique:
        raise ValueError("Out-of-fold SHAP rows do not cover the score roster exactly once")
    result = data[["service", "requirement_id", "variant", "model", "method", "requirement_chars"]].copy()
    result["outcome"] = kind
    result["observed"] = target
    result["predicted"] = predictions
    result["training_mean_baseline"] = baselines
    result = pd.concat([result, attribution.reset_index(drop=True)], axis=1)
    if kind == "mutation_score":
        metrics = {
            "mae": float(mean_absolute_error(target, predictions)),
            "baseline_mae": float(mean_absolute_error(target, baselines)),
            "r2": float(r2_score(target, predictions)),
        }
    else:
        metrics = {
            "brier": float(brier_score_loss(target, predictions)),
            "baseline_brier": float(brier_score_loss(target, baselines)),
            "roc_auc": float(roc_auc_score(target, predictions)),
            "nonpass_prevalence": float(target.mean()),
        }
    importance = {
        factor: float(np.abs(result[f"shap_{factor}"].to_numpy()).mean())
        for factor in FACTORS
    }
    method_attributions = (
        result.groupby(["variant", "method"], sort=True)["shap_method"]
        .mean()
        .to_dict()
    )
    summary = {
        "cross_validated_metrics": metrics,
        "mean_absolute_oof_shap": importance,
        "mean_signed_method_shap_by_variant": {
            f"{variant}|{method}": float(value)
            for (variant, method), value in method_attributions.items()
        },
    }
    return summary, result


def main() -> None:
    data = load_data()
    splitter = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
    splits = list(splitter.split(data[FACTORS], data["service"], data["requirement_group"]))
    for train, test in splits:
        if set(data.loc[train, "requirement_group"]) & set(data.loc[test, "requirement_group"]):
            raise ValueError("Requirement leaked across validation folds")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summary = {
        "design": "post-hoc local surrogate; 5-fold service-stratified grouped out-of-fold SHAP",
        "rows": len(data),
        "requirement_groups": data["requirement_group"].nunique(),
        "seed": SEED,
        "features": FACTORS,
        "model": "RandomForest, 160 trees, max_depth=6, min_samples_leaf=8, max_features=0.8",
        "shap_background": "tree_path_dependent",
        "software_versions": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "shap": shap.__version__,
        },
        "source_sha256": {
            "requirement_scores.csv": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "explanation_cases.csv": hashlib.sha256(EXPLANATIONS.read_bytes()).hexdigest(),
        },
        "folds": [
            {
                "fold": fold,
                "train_rows": len(train),
                "test_rows": len(test),
                "test_requirement_groups": int(data.loc[test, "requirement_group"].nunique()),
                "test_service_rows": data.loc[test, "service"].value_counts().sort_index().to_dict(),
            }
            for fold, (train, test) in enumerate(splits, start=1)
        ],
        "outcomes": {},
    }
    outputs = []
    for outcome in ("mutation_score", "nonpass"):
        outcome_summary, rows = run_outcome(data, outcome, splits)
        summary["outcomes"][outcome] = outcome_summary
        outputs.append(rows)
    pd.concat(outputs, ignore_index=True).to_csv(OUTPUT / "out_of_fold_predictions_and_shap.csv", index=False)
    with (OUTPUT / "summary.json").open("w", encoding="utf-8") as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
