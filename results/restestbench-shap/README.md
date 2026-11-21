# Post hoc SHAP analysis of saved RESTestBench outcomes

Run from the repository root with the versions in `requirements-analysis.txt`:

```text
python scripts/analyze_restestbench_shap.py
```

The script reads `results/restestbench-confirmatory/requirement_scores.csv` and `results/restestbench-xai/explanation_cases.csv`. It does not run RESTestBench, call Groq, or fine-tune an LLM. It writes:

- `summary.json`: source hashes, dependency versions, five-fold split details, out-of-fold metrics, and grouped SHAP summaries.
- `out_of_fold_predictions_and_shap.csv`: one out-of-fold prediction and feature-group SHAP attribution per case and outcome.

Each fold holds out complete requirements (both wording variants, both endpoints, and all three generation methods), stratified by service. The features are generation method, endpoint, requirement form, service, and requirement character count. Plan and execution attributes are excluded as predictors. SHAP decompositions are checked for additivity against the surrogate's predictions.

Interpretation is limited to the fitted local surrogates. The attributions do not explain how either LLM internally generated its assertions, establish semantic support for quotations, or estimate causal effects. The primary paired experiment remains the basis for the paper's performance claims.
