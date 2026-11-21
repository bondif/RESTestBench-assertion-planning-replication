# RESTestBench confirmatory artifact

This directory contains the outputs analyzed in the accompanying manuscript. See the repository root `README.md` for reproduction commands.
The upstream dataset is the public RESTestBench repository at commit
`4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae`; requirement ID 1 is excluded in
each service, leaving 62 FastAPI, 28 NestJS RealWorld, and 13 TodoApp
requirements (103 total). There are 12 method × model × precision conditions
and 1,236 requirement-condition rows.

## Contents

- `requirement_scores.csv`: per-requirement outcomes and source/trace checks.
- The legacy analysis field `false_failure_rate` is a full-roster pristine
  non-pass rate: missing or invalid tests remain in its denominator and count
  as non-passes; it is not conditional on an executable test.
- `condition_summary.csv`, `service_condition_summary.csv`: descriptive results.
- `paired_contrasts.csv`: paired effects and service-stratified bootstrap CIs.
- `service_paired_contrasts.csv`: exploratory model-averaged effects and
  requirement-bootstrap intervals within each benchmark service.
- `generation_metrics.csv`, `execution_diagnostics.csv`: API attempts, usage,
  cost, and test-execution failure classes.
- `paired_analysis.json`: complete machine-readable analysis.
- `runs/`: generated pytest sources, manifests, pristine/mutant outcomes, and
  run configurations.
- `traces/`: prompts, successful model responses, token usage, cost, and
  separately recorded failed API attempts. No API credentials are included.
- `run_config/`: condition and operational-rerun settings.
- `figures/`: publication forest plot in PDF and 400-dpi PNG.
- `groq_budget.json`, `cost-reconciliation.json`: budget ledger and conservative
  trace-based reconciliation. The higher trace-summed value is reported because
  it exceeds the ledger by $0.02338.
- `artifact-manifest.json`: SHA-256 checksums for all packaged result files, excluding Python and pytest caches.
- `pre-timeout-rerun-analysis.json`: preserved pre-rerun aggregate for audit;
  it is not used for the final manuscript estimates.

## Reproduce analysis and figure (no API calls)

From the repository root, install the plotting dependencies with
`pip install -r requirements-analysis.txt`, then set:

```bash
export RESTESTBENCH_ROOT="$PWD/benchmark/RESTestBench"
python scripts/analyze_restestbench.py
python scripts/plot_restestbench.py
python scripts/manifest_restestbench_artifact.py --verify
```

Regenerate the manifest after an intentional artifact change with
`python scripts/manifest_restestbench_artifact.py`.

The analysis verifies the requirement roster against the benchmark checkout and
fills any absent evaluation record with a zero-score row, preserving the
predeclared denominator. The final matrix has 103 paired requirements for each
condition. The 95% intervals use 20,000 requirement-cluster bootstrap samples,
resampling requirements within service; the model-stratified summary averages
the two model effects within each requirement before resampling.
Service-specific paired contrasts are exploratory and condition on these three
benchmark services; they do not treat the services as a random sample of all
REST APIs.

Regenerating model outputs requires a Groq API key, a fresh authorized budget,
and the provider model IDs in the protocol. No fine-tuning is used. Do not
rerun paid generation merely to reproduce the analysis; the response traces
and generated tests needed for the reported analysis are included here.

## Important operational notes

The attempt audit found 2,070 successful responses and 51 failed API attempts,
including repeated calls in two conditions. All attempts are retained in the
traces; see operational amendment 7 in `../../protocol-restestbench.md`. Seven
pristine test executions timed out under the corrected process-group runner;
these remain failures under the benchmark scoring rule, with no mutant kills
credited for those requirements. Missing outputs remain zero-scored rather
than dropped. The output directory therefore represents the final corrected
analysis, not the exploratory NAT2TEST/RBUFFER pilot.

