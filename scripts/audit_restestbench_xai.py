"""Audit the saved quotation explanations without new model calls.

The script treats an explanation as a plan claim paired with a verbatim
requirement span. It reports provenance and granularity, not entailment.
"""

from __future__ import annotations

import csv
import json
import re
import statistics
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results" / "restestbench-confirmatory"
OUTPUT = ROOT / "results" / "restestbench-xai"
CASE_PATTERN = re.compile(r"^(?P<service>.+)-req_(?P<requirement_id>\d+)-.+$")
REQUIREMENT_PATTERN = re.compile(
    r"Natural-language requirement:\n(?P<requirement>.*?)\n\nOpenAPI specification",
    re.DOTALL,
)
NUMBER_PATTERN = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])")


def parse_plan(raw: str) -> list[dict] | None:
    candidate = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
    try:
        obj = json.loads(candidate)
    except json.JSONDecodeError:
        return None
    assertions = obj.get("assertions") if isinstance(obj, dict) else None
    return assertions if isinstance(assertions, list) else None


def load_scores() -> dict[tuple[str, str, str, int], dict]:
    with (SOURCE / "requirement_scores.csv").open(newline="", encoding="utf-8") as stream:
        rows = csv.DictReader(stream)
        return {
            (row["model"], row["variant"], row["service"], int(row["requirement_id"])): row
            for row in rows
            if row["method"] == "quote-gated"
        }


def audit() -> tuple[list[dict], list[dict], dict]:
    scores = load_scores()
    cases: list[dict] = []
    claims: list[dict] = []
    for model_dir in sorted((SOURCE / "traces").iterdir()):
        if not model_dir.is_dir():
            continue
        for variant in ("precise", "vague"):
            trace_dir = model_dir / f"quote-gated-{variant}"
            if not trace_dir.is_dir():
                continue
            for trace in sorted(trace_dir.glob("*.jsonl")):
                if trace.name == "failures.jsonl":
                    continue
                records = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines() if line.strip()]
                plans = [row for row in records if row.get("stage") == "plan" and isinstance(row.get("response"), str)]
                codes = [row for row in records if row.get("stage") == "planned_code" and isinstance(row.get("response"), str)]
                if not plans:
                    continue
                plan = plans[-1]
                match = REQUIREMENT_PATTERN.search(plan.get("prompt", ""))
                case_match = CASE_PATTERN.match(plan["case_id"])
                if match is None or case_match is None:
                    raise ValueError(f"Cannot parse case or requirement in {trace}")
                requirement = match.group("requirement")
                service = case_match.group("service")
                requirement_id = int(case_match.group("requirement_id"))
                model = plan["model"]
                parsed = parse_plan(plan["response"])
                accepted_plan = [
                    {"claim": item["claim"].strip(), "evidence": item["evidence"]}
                    for item in (parsed or [])
                    if isinstance(item, dict)
                    and isinstance(item.get("claim"), str)
                    and item["claim"].strip()
                    and isinstance(item.get("evidence"), str)
                    and item["evidence"]
                    and item["evidence"] in requirement
                ]
                code_plan = None
                if codes and "planned_assertions:\n" in codes[-1].get("prompt", ""):
                    tail = codes[-1]["prompt"].rsplit("planned_assertions:\n", 1)[-1]
                    try:
                        code_plan = json.loads(tail).get("assertions")
                    except (json.JSONDecodeError, AttributeError):
                        pass
                score = scores.get((model, variant, service, requirement_id))
                case = {
                    "case_id": plan["case_id"],
                    "model": model,
                    "variant": variant,
                    "service": service,
                    "requirement_id": requirement_id,
                    "requirement": requirement,
                    "requirement_chars": len(requirement),
                    "plan_responses": len(plans),
                    "code_responses": len(codes),
                    "plan_response_chars": len(plan["response"]),
                    "plan_finish_reason": plan.get("finish_reason", ""),
                    "plan_failure_kind": (
                        "empty_response" if not plan["response"].strip()
                        else "unparseable_response" if parsed is None
                        else "no_candidates" if not parsed
                        else "none"
                    ),
                    "parse_ok": parsed is not None,
                    "candidate_count": len(parsed) if parsed is not None else 0,
                    "accepted_count": 0,
                    "rejected_count": 0,
                    "code_prompt_plan_count": len(code_plan) if isinstance(code_plan, list) else None,
                    "code_prompt_matches_accepted_plan": code_plan == accepted_plan if code_plan is not None else None,
                    "mutation_score": float(score["all_mutant_score_fraction"]) if score else None,
                    "pristine_pass": score["passes_on_valid"] == "True" if score else None,
                }
                for index, item in enumerate(parsed or []):
                    claim = item.get("claim") if isinstance(item, dict) else None
                    evidence = item.get("evidence") if isinstance(item, dict) else None
                    accepted = (
                        isinstance(claim, str)
                        and bool(claim.strip())
                        and isinstance(evidence, str)
                        and bool(evidence)
                        and evidence in requirement
                    )
                    if accepted:
                        case["accepted_count"] += 1
                    else:
                        case["rejected_count"] += 1
                    quote_fraction = len(evidence) / len(requirement) if isinstance(evidence, str) and requirement else None
                    claims.append({
                        "case_id": case["case_id"],
                        "model": model,
                        "variant": variant,
                        "service": service,
                        "requirement_id": requirement_id,
                        "claim_index": index,
                        "requirement": requirement,
                        "claim": claim if isinstance(claim, str) else "",
                        "evidence": evidence if isinstance(evidence, str) else "",
                        "accepted": accepted,
                        "quote_chars": len(evidence) if isinstance(evidence, str) else 0,
                        "quote_fraction": quote_fraction,
                        "quote_is_whole_requirement": isinstance(evidence, str) and evidence.strip() == requirement.strip(),
                        "new_numeric_literals": ";".join(sorted(set(NUMBER_PATTERN.findall(claim)) - set(NUMBER_PATTERN.findall(evidence)))) if isinstance(claim, str) and isinstance(evidence, str) else "",
                    })
                cases.append(case)

    summary: dict = {
        "cases_with_plan_trace": len(cases),
        "cases_by_variant": dict(Counter(case["variant"] for case in cases)),
        "cases_by_model": dict(Counter(case["model"] for case in cases)),
        "parse_failures": sum(not case["parse_ok"] for case in cases),
        "plan_failure_kinds": dict(Counter(case["plan_failure_kind"] for case in cases)),
        "plan_failure_finish_reasons": dict(Counter(
            f"{case['plan_failure_kind']}|{case['plan_finish_reason']}"
            for case in cases if case["plan_failure_kind"] != "none"
        )),
        "cases_with_no_candidates": sum(case["candidate_count"] == 0 for case in cases),
        "cases_with_no_accepted_claims": sum(case["accepted_count"] == 0 for case in cases),
        "candidate_claims": len(claims),
        "accepted_claims": sum(row["accepted"] for row in claims),
        "rejected_claims": sum(not row["accepted"] for row in claims),
        "whole_requirement_quotes": sum(row["accepted"] and row["quote_is_whole_requirement"] for row in claims),
        "quotes_over_80_percent": sum(row["accepted"] and row["quote_fraction"] is not None and row["quote_fraction"] >= 0.8 for row in claims),
        "missing_scores": sum(case["mutation_score"] is None for case in cases),
        "code_prompt_plan_matches": sum(case["code_prompt_matches_accepted_plan"] is True for case in cases),
        "code_prompt_plan_mismatches": sum(case["code_prompt_matches_accepted_plan"] is False for case in cases),
        "code_prompt_plan_unavailable": sum(case["code_prompt_matches_accepted_plan"] is None for case in cases),
        "cases_without_explanation_but_nonzero_mutation": sum(case["accepted_count"] == 0 and case["mutation_score"] is not None and case["mutation_score"] > 0 for case in cases),
        "claims_with_new_numeric_literals": sum(row["accepted"] and bool(row["new_numeric_literals"]) for row in claims),
        "median_quote_fraction": statistics.median(row["quote_fraction"] for row in claims if row["accepted"]),
    }
    summary["condition_breakdown"] = {}
    for model in sorted({case["model"] for case in cases}):
        for variant in ("precise", "vague"):
            subset = [case for case in cases if case["model"] == model and case["variant"] == variant]
            key = f"{model}|{variant}"
            summary["condition_breakdown"][key] = {
                "cases": len(subset),
                "parse_failures": sum(not case["parse_ok"] for case in subset),
                "empty_responses": sum(case["plan_failure_kind"] == "empty_response" for case in subset),
                "cases_without_explanation_but_nonzero_mutation": sum(case["accepted_count"] == 0 and case["mutation_score"] is not None and case["mutation_score"] > 0 for case in subset),
                "mean_mutation_with_explanation": sum(case["mutation_score"] for case in subset if case["accepted_count"] > 0) / max(1, sum(case["accepted_count"] > 0 for case in subset)),
                "mean_mutation_without_explanation": sum(case["mutation_score"] for case in subset if case["accepted_count"] == 0) / max(1, sum(case["accepted_count"] == 0 for case in subset)),
                "whole_requirement_quotes": sum(row["quote_is_whole_requirement"] for row in claims if row["model"] == model and row["variant"] == variant),
                "accepted_claims": sum(row["accepted"] for row in claims if row["model"] == model and row["variant"] == variant),
            }
    for variant in ("precise", "vague"):
        subset = [row for row in claims if row["variant"] == variant]
        summary[f"{variant}_claims"] = {
            "candidates": len(subset),
            "accepted": sum(row["accepted"] for row in subset),
            "rejected": sum(not row["accepted"] for row in subset),
            "whole_requirement_quotes": sum(row["accepted"] and row["quote_is_whole_requirement"] for row in subset),
        }
    return cases, claims, summary


def audit_control_plans(reference_cases: list[dict]) -> tuple[list[dict], dict]:
    """Measure plan availability in the matched two-stage control."""
    rows = []
    for model_dir in sorted((SOURCE / "traces").iterdir()):
        if not model_dir.is_dir():
            continue
        for variant in ("precise", "vague"):
            trace_dir = model_dir / f"two-stage-{variant}"
            if not trace_dir.is_dir():
                continue
            for trace in sorted(trace_dir.glob("*.jsonl")):
                if trace.name == "failures.jsonl":
                    continue
                records = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines() if line.strip()]
                plans = [row for row in records if row.get("stage") == "plan" and isinstance(row.get("response"), str)]
                if not plans:
                    continue
                plan = plans[-1]
                case_match = CASE_PATTERN.match(plan["case_id"])
                if case_match is None:
                    raise ValueError(f"Cannot parse case in {trace}")
                parsed = parse_plan(plan["response"])
                valid_claims = [
                    item["claim"] for item in (parsed or [])
                    if isinstance(item, dict) and isinstance(item.get("claim"), str) and item["claim"].strip()
                ]
                rows.append({
                    "case_id": plan["case_id"],
                    "model": plan["model"],
                    "variant": variant,
                    "service": case_match.group("service"),
                    "requirement_id": int(case_match.group("requirement_id")),
                    "plan_response_chars": len(plan["response"]),
                    "plan_finish_reason": plan.get("finish_reason", ""),
                    "missing_trace": False,
                    "parse_ok": parsed is not None,
                    "claim_count": len(valid_claims),
                    "has_claim": bool(valid_claims),
                })
    present = {(row["model"], row["variant"], row["service"], row["requirement_id"]) for row in rows}
    for case in reference_cases:
        key = (case["model"], case["variant"], case["service"], case["requirement_id"])
        if key in present:
            continue
        rows.append({
            "case_id": case["case_id"],
            "model": case["model"],
            "variant": case["variant"],
            "service": case["service"],
            "requirement_id": case["requirement_id"],
            "plan_response_chars": 0,
            "plan_finish_reason": "",
            "missing_trace": True,
            "parse_ok": False,
            "claim_count": 0,
            "has_claim": False,
        })
    summary = {"control_plan_cases": len(rows), "condition_breakdown": {}}
    for model in sorted({row["model"] for row in rows}):
        for variant in ("precise", "vague"):
            subset = [row for row in rows if row["model"] == model and row["variant"] == variant]
            summary["condition_breakdown"][f"{model}|{variant}"] = {
                "cases": len(subset),
                "parse_failures": sum(not row["parse_ok"] for row in subset),
                "no_claims": sum(not row["has_claim"] for row in subset),
                "length_failures": sum(not row["parse_ok"] and row["plan_finish_reason"] == "length" for row in subset),
                "missing_traces": sum(row["missing_trace"] for row in subset),
            }
    return rows, summary


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    cases, claims, summary = audit()
    controls, control_summary = audit_control_plans(cases)
    summary["matched_two_stage_control"] = control_summary
    qg_map = {(row["model"], row["variant"], row["service"], row["requirement_id"]): row for row in cases}
    control_map = {(row["model"], row["variant"], row["service"], row["requirement_id"]): row for row in controls}
    if qg_map.keys() != control_map.keys():
        raise ValueError("Quote-gated and matched-control plan rosters differ")
    summary["paired_plan_availability"] = {}
    for model in sorted({row["model"] for row in cases}):
        for variant in ("precise", "vague"):
            pairs = [
                (int(qg_map[key]["accepted_count"] > 0), int(control_map[key]["has_claim"]))
                for key in sorted(qg_map)
                if key[0] == model and key[1] == variant
            ]
            summary["paired_plan_availability"][f"{model}|{variant}"] = {
                "both_available": sum(q == 1 and c == 1 for q, c in pairs),
                "quote_only": sum(q == 1 and c == 0 for q, c in pairs),
                "control_only": sum(q == 0 and c == 1 for q, c in pairs),
                "neither": sum(q == 0 and c == 0 for q, c in pairs),
                "quote_minus_control_pp": 100 * sum(q - c for q, c in pairs) / len(pairs),
            }
    write_csv(OUTPUT / "explanation_cases.csv", cases)
    write_csv(OUTPUT / "explanation_claims.csv", claims)
    write_csv(OUTPUT / "control_plan_cases.csv", controls)
    (OUTPUT / "explanation_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
