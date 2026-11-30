# RESTestBench assertion-planning replication package

This package accompanies *Quotation-Conditioned Assertion Planning for REST API Testing: An Evaluation on RESTestBench*. It contains the prompts and model responses, generated pytest files, unmodified-service and mutant execution records, case-level scores, analysis code, derived tables, figures, and SHA-256 checksums used in the manuscript. No provider calls are needed to reproduce the reported analyses.

The archived condition identifier `quote-gated` denotes the quotation-conditioned planning method in the manuscript. Its substring check rejected none of the 738 candidates in parseable plans. The reported method contrast therefore concerns quotation-conditioned prompting and plan structure, not rejection by the check.

## Source benchmark

The public RESTestBench source, requirements, OpenAPI specifications, services, and mutants are maintained at <https://github.com/casablancahotelsoftware/RESTestBench>. The experiment used commit `4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae`. Obtain that exact revision separately:

```bash
git clone https://github.com/casablancahotelsoftware/RESTestBench.git benchmark/RESTestBench
git -C benchmark/RESTestBench checkout 4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae
```

Requirement ID 1 was excluded in each service under the frozen protocol. The analyzed roster has 62 FastAPI, 28 NestJS RealWorld, and 13 TodoApp requirements. The complete factorial matrix has 1,236 requirement-condition rows: three generation methods, two model endpoints, and precise and vague variants of 103 requirements.

## Package map

| Path | Contents |
| --- | --- |
| `protocol-restestbench.md` | Frozen design and dated operational amendments. |
| `scripts/restestbench_groq.py` | Generation adapter, prompts, quotation-plan parsing, and execution integration. |
| `results/restestbench-confirmatory/traces/` | Per-case prompts, model responses, usage records, and failed-call records. |
| `results/restestbench-confirmatory/runs/` | Generated tests, run manifests, pristine and mutant evaluation outputs. |
| `results/restestbench-confirmatory/run_config/` | Condition settings and operational rerun records. |
| `results/restestbench-confirmatory/requirement_scores.csv` | Full case-level analysis matrix, including zero-scored missing evaluations. |
| `results/restestbench-confirmatory/paired_contrasts.csv` | Primary paired contrasts and intervals. |
| `results/restestbench-xai/` | Deterministic quotation-provenance audit and plan-availability results. |
| `results/restestbench-shap/` | Grouped-validation surrogate predictions and SHAP attributions. |
| `results/restestbench-confirmatory/artifact-manifest.json` | SHA-256 and byte size for every distributed confirmatory result file. |
| `release-manifest.json` | SHA-256 and byte size for every distributable file in this repository. |

The confirmatory directory also contains aggregate tables, execution diagnostics, a forest plot, and an earlier pre-rerun analysis retained for audit. The archived trace and generated-test files are observations from the original experiment; rerunning a model may produce different responses.

## Verify the archive

From this repository root, run:

```bash
python scripts/manifest_restestbench_artifact.py --verify
python scripts/verify_release.py
```

The first command verifies the confirmatory archive; the second verifies the whole package, including scripts and derived XAI and SHAP results. Python and pytest caches are ignored in both manifests.

## Reproduce the analysis without provider calls

Use Python 3.11 or newer. The primary analysis and explanation audit use the Python standard library. The `.env.example` file lists every environment variable read by the included scripts. The scripts do not load `.env` files automatically. On Linux or macOS, load a local copy into the shell before running commands:

```bash
cp .env.example .env
set -a; . ./.env; set +a
python scripts/analyze_restestbench.py
python scripts/audit_restestbench_xai.py
python scripts/analyze_restestbench_xai.py
```

On PowerShell, set the benchmark path directly:

```powershell
$env:RESTESTBENCH_ROOT = (Resolve-Path 'benchmark/RESTestBench').Path
python scripts/analyze_restestbench.py
python scripts/audit_restestbench_xai.py
python scripts/analyze_restestbench_xai.py
```

The analysis scripts write to `results/`. Work in a fresh copy if you want to preserve the distributed files and their checksums. To reproduce the forest and SHAP figures, install the dependencies and run:

```bash
python -m pip install -r requirements-analysis.txt
python scripts/plot_restestbench.py
python scripts/analyze_restestbench_shap.py
python scripts/plot_restestbench_shap.py
```

The primary estimator resamples requirements within each service. The SHAP analysis uses grouped folds that keep all observations for a requirement together; its attributions explain fitted surrogate predictions, not model reasoning or causal effects.

## Re-run generation and benchmark execution

The saved traces and results are sufficient for independent reanalysis. A fresh generation run additionally requires `GROQ_API_KEY`, a supported Linux environment, Docker, and the pinned RESTestBench checkout. The adapter accepts `--model`, `--method`, `--variant`, `--services`, `--requirements`, and `--phase`; see `python scripts/restestbench_groq.py --help`. Review `protocol-restestbench.md` and the saved `run_config/` records before attempting a new run. The source benchmark has its own license and is linked above rather than copied here. Keep credentials in a local `.env` file, which Git ignores.
