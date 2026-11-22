# Post hoc SHAP analysis of saved RESTestBench outcomes

Run from the repository root with the versions in `requirements-analysis.txt`:

```text
python scripts/analyze_restestbench_shap.py
```

The script reads `results/restestbench-confirmatory/requirement_scores.csv` and `results/restestbench-xai/explanation_cases.csv`. It does not run RESTestBench, call Groq, or fine-tune an LLM. It writes:

- `summary.json`: source hashes, dependency versions, five-fold split details, out-of-fold metrics, and grouped SHAP summaries.
- `out_of_fold_predictions_and_shap.csv`: one out-of-fold prediction and feature-group SHAP attribution per case and outcome.
- `hyperparameter_sensitivity.csv`: held-out metrics, grouped SHAP values, and factor rankings for the reported forest and six one-parameter alternatives.

To reproduce the hyperparameter check from the same archived outcomes and requirement-grouped folds, run `python scripts/analyze_restestbench_shap_sensitivity.py`. It varies tree count (80 or 320), maximum depth (4 or 8), and minimum leaf size (4 or 16), one parameter at a time around the reported 160-tree, depth-6, leaf-8 forest. The script verifies that its baseline row reproduces `summary.json`.

Each fold holds out complete requirements (both wording variants, both endpoints, and all three generation methods), stratified by service. The features are generation method, endpoint, requirement form, service, and requirement character count. Plan and execution attributes are excluded as predictors. SHAP decompositions are checked for additivity against the surrogate's predictions.

Interpretation is limited to the fitted local surrogates. The attributions do not explain how either LLM internally generated its assertions, establish semantic support for quotations, or estimate causal effects. The primary paired experiment remains the basis for the paper's performance claims.
