# RESTestBench explanation audit

This directory contains a deterministic, post hoc audit of saved traces from `../restestbench-confirmatory`. It introduces no new benchmark runs.

- `explanation_cases.csv`: one row per quotation-conditioned requirement/model/variant case (archived identifier `quote-gated`), including plan parse status, accepted claims, prompt propagation, and linked mutation score.
- `explanation_claims.csv`: one row per candidate claim--quotation pair with lexical and granularity diagnostics.
- `control_plan_cases.csv`: matched two-stage plan availability.
- `explanation_summary.json`: counts and condition breakdowns.
- `plan_availability_contrasts.json`: paired service-stratified bootstrap differences, 20,000 resamples with seed 20261013.
- `support_sample.csv`: an unlabeled sample prepared for possible future semantic annotation. It must not be interpreted as a judged support dataset.

Reproduce with `python scripts/audit_restestbench_xai.py` and then `python scripts/analyze_restestbench_xai.py` from the repository root. The script files live in `../../scripts/`.

The audit defines an available explanation as at least one accepted claim paired with a verbatim requirement substring. Exact matching verifies provenance only. The 17 numeric-literal flags are surface diagnostics, not semantic-support judgments. No independent semantic-support labels were obtained for this version.
