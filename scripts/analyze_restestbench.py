"""Paired requirement-level analysis for the local RESTestBench extension."""

from __future__ import annotations

import csv
import json
import os
import random
import re
import statistics
import sys
import ast
import hashlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get(
    "RESTESTBENCH_RESULTS_DIR", str(ROOT / "results" / "restestbench-confirmatory")
)).expanduser().resolve()
BENCHMARK_ROOT = Path(os.environ.get("RESTESTBENCH_ROOT", "/__missing_RESTestBench_root__")).expanduser()
RUNS = OUT / "runs"
MODELS = ["openai_gpt-oss-120b", "qwen_qwen3.8-27b"]
METHODS = ["direct", "two-stage", "quote-gated"]
VARIANTS = ["precise", "vague"]


def expected_requirements() -> dict[str, dict[int, int]]:
    """Read the frozen benchmark inputs so absent evaluations remain in-denominator."""
    if not BENCHMARK_ROOT.is_dir():
        raise FileNotFoundError(
            "Set RESTESTBENCH_ROOT to the checked-out RESTestBench source; "
            "the confirmatory analysis requires its complete requirement roster."
        )
    result: dict[str, dict[int, int]] = {}
    for service in ("fastapi", "nestjs-realworld", "todoapp"):
        service_dir = BENCHMARK_ROOT / "data" / "requirements" / service
        if not service_dir.is_dir():
            raise FileNotFoundError(f"Missing benchmark requirements: {service_dir}")
        for path in service_dir.glob("requirement_*.json"):
            requirement = json.loads(path.read_text(encoding="utf-8"))
            rid = int(requirement["id"])
            if rid == 1:  # Frozen protocol exclusion due to design-stage inspection.
                continue
            result.setdefault(service, {})[rid] = len(requirement.get("mutants", []))
    counts = {service: len(items) for service, items in result.items()}
    if counts != {"fastapi": 62, "nestjs-realworld": 28, "todoapp": 13}:
        raise ValueError(f"Unexpected confirmatory requirement roster: {counts}")
    return result


def complete_requirement_roster(
    values: dict[tuple[str, int], dict],
    roster: dict[str, dict[int, int]],
    model: str,
    method: str,
    variant: str,
) -> dict[tuple[str, int], dict]:
    """Add zero-scored rows for expected requirements missing from evaluation."""
    for service, requirements in roster.items():
        for rid, n_mutants in requirements.items():
            values.setdefault((service, rid), {
                "model": model.replace("_", "/", 1),
                "method": method,
                "variant": variant,
                "service": service,
                "requirement_id": rid,
                "num_mutants": n_mutants,
                "passes_on_valid": False,
                "all_mutant_score_fraction": 0.0,
                "conditional_kill_fraction": None,
                "syntax_valid": False,
                "source_matches_latest_successful_trace": None,
            })
    return values


def extracted_code(text: str) -> str:
    blocks = re.findall(r"```(?:python)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    return (max(blocks, key=len).strip() if blocks else text.strip()) + "\n"


def failure_class(record: dict) -> str:
    output = str(record.get("output", ""))
    lowered = output.lower()
    if record.get("return_code") == -1 or "test timed out after" in lowered or "timeoutexpired" in lowered:
        return "timeout"
    if any(marker in lowered for marker in ("connectionerror", "connection refused", "max retries exceeded", "connecttimeout", "readtimeout")):
        return "connection_or_service_unavailable"
    if any(marker in lowered for marker in ("syntaxerror", "error during collection", "importerror")):
        return "collection_or_syntax_error"
    if "assertionerror" in lowered or "assert " in lowered:
        return "assertion_failure"
    return "other_failure"


def read_run(model: str, method: str, variant: str) -> dict[tuple[str, int], dict]:
    path = RUNS / f"{model}__{method}-{variant}"
    rows = {}
    if not path.exists():
        return rows
    for service_dir in sorted(p for p in path.iterdir() if p.is_dir()):
        eval_path = service_dir / "evaluation_results.json"
        if not eval_path.is_file():
            continue
        payload = json.loads(eval_path.read_text(encoding="utf-8"))
        for req in payload.get("requirements", []):
            valid = req.get("valid_test") or {}
            n_mutants = int(req.get("num_mutants", 0))
            passed = bool(valid.get("passes_on_valid", False))
            score = int(valid.get("score", 0))
            test_path = service_dir / "generated_tests" / f"req_{req['requirement_id']}" / "test.py"
            try:
                test_source = test_path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                test_source = ""
            try:
                ast.parse(test_source)
                syntax_valid = bool(test_source.strip())
            except SyntaxError:
                syntax_valid = False
            case_id = f"{service_dir.name}-req_{req['requirement_id']}-{model}"
            trace_path = OUT / "traces" / model / f"{method}-{variant}" / f"{case_id}.jsonl"
            trace_responses = []
            if trace_path.is_file():
                for line in trace_path.read_text(encoding="utf-8").splitlines():
                    record = json.loads(line)
                    if "response" in record:
                        trace_responses.append(record["response"])
            latest_source_matches = (hashlib.sha256(test_source.encode("utf-8")).hexdigest()
                                     == hashlib.sha256(extracted_code(trace_responses[-1]).encode("utf-8")).hexdigest()) if trace_responses else None
            rows[(service_dir.name, int(req["requirement_id"]))] = {
                "model": model.replace("_", "/", 1),
                "method": method,
                "variant": variant,
                "service": service_dir.name,
                "requirement_id": int(req["requirement_id"]),
                "num_mutants": n_mutants,
                "passes_on_valid": passed,
                "all_mutant_score_fraction": score / n_mutants if n_mutants else None,
                "conditional_kill_fraction": len(valid.get("mutants_killed", [])) / n_mutants if passed and n_mutants else None,
                "syntax_valid": syntax_valid,
                "source_matches_latest_successful_trace": latest_source_matches,
            }
    return rows


def stratified_bootstrap(values: dict[str, list[float]], iterations: int = 20_000, seed: int = 20261005) -> tuple[float, float]:
    rng = random.Random(seed)
    draws = []
    for _ in range(iterations):
        sample = []
        for service_values in values.values():
            if service_values:
                sample.extend(rng.choices(service_values, k=len(service_values)))
        if sample:
            draws.append(statistics.mean(sample))
    draws.sort()
    return draws[int(0.025 * len(draws))], draws[min(len(draws) - 1, int(0.975 * len(draws)))]


def main() -> None:
    roster = expected_requirements()
    all_rows = []
    raw = {}
    for model in MODELS:
        for method in METHODS:
            for variant in VARIANTS:
                values = read_run(model, method, variant)
                # Intention-to-evaluate denominator: missing model output, failed
                # generation, or omitted benchmark evaluation is a zero-scoring
                # requirement, never silently dropped from a condition or contrast.
                values = complete_requirement_roster(values, roster, model, method, variant)
                raw[(model, method, variant)] = values
                all_rows.extend(values.values())

    OUT.mkdir(parents=True, exist_ok=True)
    detail_path = OUT / "requirement_scores.csv"
    fields = ["model", "method", "variant", "service", "requirement_id", "num_mutants", "passes_on_valid", "all_mutant_score_fraction", "conditional_kill_fraction", "syntax_valid", "source_matches_latest_successful_trace"]
    with detail_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(all_rows, key=lambda r: (r["model"], r["variant"], r["method"], r["service"], r["requirement_id"])))

    summary = {"design": "paired requirement-cluster, bootstrap stratified by service", "bootstrap_iterations": 20000, "seed": 20261005, "conditions": [], "service_conditions": [], "service_contrasts": [], "generation_metrics": [], "execution_diagnostics": [], "contrasts": []}
    for model in MODELS:
        for variant in VARIANTS:
            for method in METHODS:
                rows = raw[(model, method, variant)]
                vals = [r for r in rows.values() if r["all_mutant_score_fraction"] is not None]
                expected_count = sum(len(requirements) for requirements in roster.values())
                if len(vals) != expected_count:
                    raise ValueError(
                        f"Incomplete/duplicated denominator for {model}/{method}/{variant}: "
                        f"expected {expected_count}, found {len(vals)}"
                    )
                condition = {
                    "model": model.replace("_", "/", 1), "variant": variant, "method": method,
                    "n_requirements": len(vals),
                    "false_failure_rate": 1 - statistics.mean(r["passes_on_valid"] for r in vals) if vals else None,
                    "all_mutant_score_mean": statistics.mean(r["all_mutant_score_fraction"] for r in vals) if vals else None,
                    "conditional_kill_mean_when_pristine_passes": statistics.mean(r["conditional_kill_fraction"] for r in vals if r["conditional_kill_fraction"] is not None) if any(r["conditional_kill_fraction"] is not None for r in vals) else None,
                    "syntax_valid_rate": statistics.mean(r["syntax_valid"] for r in vals) if vals else None,
                    "source_matches_latest_successful_trace_rate": statistics.mean(r["source_matches_latest_successful_trace"] for r in vals if r["source_matches_latest_successful_trace"] is not None) if any(r["source_matches_latest_successful_trace"] is not None for r in vals) else None,
                }
                summary["conditions"].append(condition)
                for service in sorted({r["service"] for r in vals}):
                    service_rows = [r for r in vals if r["service"] == service]
                    summary["service_conditions"].append({
                        "model": condition["model"], "variant": variant, "method": method,
                        "service": service, "n_requirements": len(service_rows),
                        "false_failure_rate": 1 - statistics.mean(r["passes_on_valid"] for r in service_rows),
                        "all_mutant_score_mean": statistics.mean(r["all_mutant_score_fraction"] for r in service_rows),
                        "conditional_kill_mean_when_pristine_passes": statistics.mean(r["conditional_kill_fraction"] for r in service_rows if r["conditional_kill_fraction"] is not None) if any(r["conditional_kill_fraction"] is not None for r in service_rows) else None,
                        "syntax_valid_rate": statistics.mean(r["syntax_valid"] for r in service_rows),
                        "source_matches_latest_successful_trace_rate": statistics.mean(r["source_matches_latest_successful_trace"] for r in service_rows if r["source_matches_latest_successful_trace"] is not None) if any(r["source_matches_latest_successful_trace"] is not None for r in service_rows) else None,
                    })
                trace_dir = OUT / "traces" / model / f"{method}-{variant}"
                successful = []
                if trace_dir.is_dir():
                    for trace in trace_dir.glob("*.jsonl"):
                        for line in trace.read_text(encoding="utf-8").splitlines():
                            record = json.loads(line)
                            if "usage" in record:
                                successful.append(record)
                failures_path = trace_dir / "failures.jsonl"
                failures = [json.loads(line) for line in failures_path.read_text(encoding="utf-8").splitlines()] if failures_path.exists() else []
                prompt_tokens = sum(int(r.get("usage", {}).get("prompt_tokens", 0)) for r in successful)
                completion_tokens = sum(int(r.get("usage", {}).get("completion_tokens", 0)) for r in successful)
                total_latency = sum(float(r.get("latency_seconds", 0)) for r in successful)
                calls_per_case = Counter(r.get("case_id", "unknown") for r in successful)
                calls_per_case.update(r.get("case_id", "unknown") for r in failures)
                expected_calls_per_case = 1 if method == "direct" else 2
                summary["generation_metrics"].append({
                    "model": condition["model"], "variant": variant, "method": method,
                    "successful_api_calls": len(successful), "failed_api_calls": len(failures),
                    "distinct_case_ids_with_api_attempts": len(calls_per_case),
                    "expected_api_calls_per_case": expected_calls_per_case,
                    "case_ids_with_more_attempts_than_method_expected": sum(n > expected_calls_per_case for n in calls_per_case.values()),
                    "excess_api_attempts_beyond_method_expected": sum(max(0, n - expected_calls_per_case) for n in calls_per_case.values()),
                    "prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
                    "total_api_latency_seconds": total_latency,
                    "mean_api_latency_seconds": total_latency / len(successful) if successful else None,
                    "inference_cost_usd": sum(float(r.get("actual_usd", 0)) for r in successful),
                    "failures_by_status": dict(Counter(str(r.get("status", r.get("error_type", "unknown"))) for r in failures)),
                })
                execution_counts: dict[str, Counter] = {}
                for service_dir in sorted(p for p in (RUNS / f"{model}__{method}-{variant}").iterdir() if p.is_dir()) if (RUNS / f"{model}__{method}-{variant}").exists() else []:
                    execution_path = service_dir / "execution_results.json"
                    if not execution_path.is_file():
                        continue
                    execution_payload = json.loads(execution_path.read_text(encoding="utf-8"))
                    for execution in execution_payload.get("results", []):
                        if execution.get("passed"):
                            continue
                        context = "pristine" if execution.get("execution_context") == "valid" else "mutated"
                        execution_counts.setdefault(service_dir.name, Counter())[f"{context}:{failure_class(execution)}"] += 1
                for service, counts in execution_counts.items():
                    summary["execution_diagnostics"].append({
                        "model": condition["model"], "variant": variant, "method": method,
                        "service": service, "failed_execution_counts": dict(counts),
                    })
            for left, right in [("two-stage", "direct"), ("quote-gated", "two-stage"), ("quote-gated", "direct")]:
                left_rows, right_rows = raw[(model, left, variant)], raw[(model, right, variant)]
                common = sorted(set(left_rows) & set(right_rows))
                deltas = {s: [] for s in {k[0] for k in common}}
                fp_deltas = {s: [] for s in deltas}
                for key in common:
                    lrow, rrow = left_rows[key], right_rows[key]
                    if lrow["all_mutant_score_fraction"] is not None and rrow["all_mutant_score_fraction"] is not None:
                        deltas[key[0]].append(lrow["all_mutant_score_fraction"] - rrow["all_mutant_score_fraction"])
                        fp_deltas[key[0]].append(float(not lrow["passes_on_valid"]) - float(not rrow["passes_on_valid"]))
                delta_values = [x for xs in deltas.values() for x in xs]
                fp_values = [x for xs in fp_deltas.values() for x in xs]
                summary["contrasts"].append({
                    "model": model.replace("_", "/", 1), "variant": variant, "contrast": f"{left} minus {right}",
                    "paired_n": len(delta_values), "mean_all_mutant_score_difference": statistics.mean(delta_values) if delta_values else None,
                    "mean_all_mutant_score_difference_ci95": stratified_bootstrap(deltas) if delta_values else (None, None),
                    "mean_false_failure_risk_difference": statistics.mean(fp_values) if fp_values else None,
                    "mean_false_failure_risk_difference_ci95": stratified_bootstrap(fp_deltas) if fp_values else (None, None),
                })

    # Model-stratified paired contrasts: average model outcomes within each
    # requirement first, then resample requirements (not model calls).
    for variant in VARIANTS:
        for left, right in [("two-stage", "direct"), ("quote-gated", "two-stage"), ("quote-gated", "direct")]:
            all_model_deltas = {}
            all_model_fp_deltas = {}
            for model in MODELS:
                left_rows, right_rows = raw[(model, left, variant)], raw[(model, right, variant)]
                for key in sorted(set(left_rows) & set(right_rows)):
                    lrow, rrow = left_rows[key], right_rows[key]
                    if lrow["all_mutant_score_fraction"] is None or rrow["all_mutant_score_fraction"] is None:
                        continue
                    all_model_deltas.setdefault(key, []).append(lrow["all_mutant_score_fraction"] - rrow["all_mutant_score_fraction"])
                    all_model_fp_deltas.setdefault(key, []).append(float(not lrow["passes_on_valid"]) - float(not rrow["passes_on_valid"]))
            by_service = {}
            fp_by_service = {}
            for (service, _rid), model_deltas in all_model_deltas.items():
                by_service.setdefault(service, []).append(statistics.mean(model_deltas))
                fp_by_service.setdefault(service, []).append(statistics.mean(all_model_fp_deltas[(service, _rid)]))
            vals = [x for xs in by_service.values() for x in xs]
            fp_vals = [x for xs in fp_by_service.values() for x in xs]
            summary["contrasts"].append({
                "model": "model-stratified average", "variant": variant,
                "contrast": f"{left} minus {right}; model means within requirement",
                "paired_n": len(vals), "mean_all_mutant_score_difference": statistics.mean(vals) if vals else None,
                "mean_all_mutant_score_difference_ci95": stratified_bootstrap(by_service) if vals else (None, None),
                "mean_false_failure_risk_difference": statistics.mean(fp_vals) if fp_vals else None,
                "mean_false_failure_risk_difference_ci95": stratified_bootstrap(fp_by_service) if fp_vals else (None, None),
            })
            # Preserve the service boundary as a first-class result. These are
            # paired requirement bootstraps within each service, not evidence
            # that the three services are a random sample of all REST APIs.
            for service in sorted(by_service):
                service_values = by_service[service]
                service_fp_values = fp_by_service[service]
                summary["service_contrasts"].append({
                    "model": "model-stratified average",
                    "variant": variant,
                    "service": service,
                    "contrast": f"{left} minus {right}; model means within requirement",
                    "paired_n": len(service_values),
                    "mean_all_mutant_score_difference": statistics.mean(service_values),
                    "mean_all_mutant_score_difference_ci95": stratified_bootstrap({service: service_values}),
                    "mean_false_failure_risk_difference": statistics.mean(service_fp_values),
                    "mean_false_failure_risk_difference_ci95": stratified_bootstrap({service: service_fp_values}),
                })

    (OUT / "paired_analysis.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for filename, rows in (
        ("condition_summary.csv", summary["conditions"]),
        ("service_condition_summary.csv", summary["service_conditions"]),
        ("paired_contrasts.csv", summary["contrasts"]),
        ("service_paired_contrasts.csv", summary["service_contrasts"]),
        ("generation_metrics.csv", summary["generation_metrics"]),
        ("execution_diagnostics.csv", summary["execution_diagnostics"]),
    ):
        if not rows:
            continue
        columns = list(dict.fromkeys(key for row in rows for key in row))
        with (OUT / filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
    print(f"Requirements scored: {len(all_rows)} row-condition observations")
    print(f"Detailed scores: {detail_path}")
    for result in summary["contrasts"]:
        print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
