"""Groq inference-only adapter and isolated RESTestBench run driver.

The upstream RESTestBench checkout is treated as read-only source material.
All generated artifacts go to nat2test-llm/results/restestbench-confirmatory.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = Path(os.environ.get("RESTESTBENCH_ROOT", str(ROOT.parent / "external" / "RESTestBench")))
OUT_ROOT = Path(os.environ.get(
    "RESTESTBENCH_RESULTS_DIR", str(ROOT / "results" / "restestbench-confirmatory")
)).expanduser().resolve()
PRIOR_SPEND_USD = 1.0031587
HARD_TOTAL_CAP_USD = 19.50  # retain $0.50 under the user's $20 cap
MODEL_PRICES = {
    "openai/gpt-oss-120b": (0.15, 0.60),
    "qwen/qwen3.8-27b": (0.80, 4.00),
}
COMPLETIONS = {"direct": 1500, "plan": 600, "planned_code": 1500}
API_URL = "https://api.groq.com/openai/v1/chat/completions"


def _jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def execute_test_kill_process_tree(command: str, test_file: Path, timeout: int = 60) -> tuple[bool, str, int, float]:
    """Run pytest in its own process group and kill descendants on timeout.

    RESTestBench uses ``shell=True``. On POSIX, ``subprocess.run``'s timeout
    can kill only the shell while leaving pytest alive during the next mutant.
    A dedicated session lets us terminate the entire process group instead.
    """
    started = time.monotonic()
    process = subprocess.Popen(
        command,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=str(test_file.parent),
        start_new_session=(os.name == "posix"),
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == "posix":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            process.kill()
        stdout, stderr = process.communicate()
        details = (stdout or "") + (stderr or "")
        output = f"Test timed out after {timeout}s"
        if details:
            output += "\n" + details
        return False, output, -1, timeout * 1000.0
    duration_ms = (time.monotonic() - started) * 1000.0
    output = (stdout or "") + (stderr or "")
    return process.returncode == 0, output, process.returncode, duration_ms


class GroqRESTestTool:
    """Non-interactive direct, two-stage, or quote-gated test generator."""

    test_file_name = "test.py"
    INTERACTIVE = False

    def __init__(self, model: str, method: str, variant: str, resume_failed_429: bool = False):
        if model not in MODEL_PRICES:
            raise ValueError(f"Unregistered model: {model}")
        if method not in {"direct", "two-stage", "quote-gated"}:
            raise ValueError(f"Unknown method: {method}")
        if variant not in {"precise", "vague"}:
            raise ValueError(f"Unknown variant: {variant}")
        if not os.environ.get("GROQ_API_KEY", "").strip():
            raise RuntimeError("GROQ_API_KEY is not available to this process")
        self.api_key = os.environ["GROQ_API_KEY"].strip()
        self.model_id = model
        self.method = method
        self.variant = variant
        self.resume_failed_429 = resume_failed_429
        self.min_call_interval = max(0.0, float(os.environ.get("GROQ_MIN_CALL_INTERVAL_SECONDS", "0")))
        self.last_call_started = 0.0
        self.approach = f"{method}-{variant}"
        self.logger = None
        self.total_cost = 0.0
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.request_count = 0
        self.budget_file = OUT_ROOT / "groq_budget.json"
        self.trace_dir = OUT_ROOT / "traces" / model.replace("/", "_") / self.approach

    def _budget(self, reserve: float = 0.0, release: float = 0.0, actual: float = 0.0) -> None:
        self.budget_file.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.budget_file.with_suffix(".lock")
        with lock_path.open("a", encoding="utf-8") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            if self.budget_file.exists():
                state = json.loads(self.budget_file.read_text(encoding="utf-8"))
            else:
                state = {
                    "prior_pilot_spend_usd": PRIOR_SPEND_USD,
                    "hard_total_cap_usd": HARD_TOTAL_CAP_USD,
                    "experiment_actual_usd": 0.0,
                    "reserved_usd": 0.0,
                }
            projected = (state["prior_pilot_spend_usd"] + state["experiment_actual_usd"]
                         + state["reserved_usd"] - release + reserve + actual)
            if projected > state["hard_total_cap_usd"]:
                raise RuntimeError("Groq spend cap reached; refusing an additional inference call")
            state["reserved_usd"] = max(0.0, state["reserved_usd"] + reserve - release)
            state["experiment_actual_usd"] += actual
            state["updated_utc"] = datetime.now(timezone.utc).isoformat()
            state["aggregate_actual_usd"] = state["prior_pilot_spend_usd"] + state["experiment_actual_usd"]
            temp_path = self.budget_file.with_name(f"{self.budget_file.name}.{os.getpid()}.tmp")
            temp_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            os.replace(temp_path, self.budget_file)

    def _call(self, prompt: str, case_id: str, stage: str) -> tuple[str, float]:
        in_price, out_price = MODEL_PRICES[self.model_id]
        max_output = COMPLETIONS[stage]
        # Conservative input reservation (2.5 chars/token) plus full output cap.
        input_reserve_tokens = math.ceil(len(prompt) / 2.5) + 200
        reserve = input_reserve_tokens * in_price / 1_000_000 + max_output * out_price / 1_000_000
        self._budget(reserve=reserve)
        body = json.dumps({
            "model": self.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": max_output,
        }).encode("utf-8")
        request = urllib.request.Request(
            API_URL,
            data=body,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "nat2test-llm-pilot-v1/1",
            },
            method="POST",
        )
        delay = self.min_call_interval - (time.monotonic() - self.last_call_started)
        if delay > 0:
            time.sleep(delay)
        self.last_call_started = time.monotonic()
        started = time.monotonic()
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            self._budget(release=reserve)
            response_body = error.read().decode("utf-8", errors="replace")[:1500].replace(self.api_key, "[REDACTED]")
            _jsonl(self.trace_dir / "failures.jsonl", {
                "case_id": case_id, "stage": stage, "status": error.code,
                "body": response_body, "at_utc": datetime.now(timezone.utc).isoformat(),
            })
            raise RuntimeError(f"Groq HTTP {error.code} for {self.model_id}; see failure trace") from None
        except Exception as error:
            self._budget(release=reserve)
            _jsonl(self.trace_dir / "failures.jsonl", {
                "case_id": case_id, "stage": stage,
                "error_type": type(error).__name__,
                "at_utc": datetime.now(timezone.utc).isoformat(),
            })
            raise RuntimeError(f"Groq request failed ({type(error).__name__}); see failure trace") from None
        elapsed = time.monotonic() - started
        content = data.get("choices", [{}])[0].get("message", {}).get("content") or ""
        usage = data.get("usage") or {}
        prompt_tokens = int(usage.get("prompt_tokens", 0))
        completion_tokens = int(usage.get("completion_tokens", 0))
        cost = prompt_tokens * in_price / 1_000_000 + completion_tokens * out_price / 1_000_000
        self._budget(release=reserve, actual=cost)
        self.total_cost += cost
        self.total_prompt_tokens += prompt_tokens
        self.total_completion_tokens += completion_tokens
        self.request_count += 1
        _jsonl(self.trace_dir / f"{case_id}.jsonl", {
            "case_id": case_id, "method": self.method, "variant": self.variant,
            "model": self.model_id, "stage": stage, "prompt": prompt,
            "response": content, "usage": usage, "actual_usd": cost,
            "latency_seconds": elapsed, "finish_reason": data.get("choices", [{}])[0].get("finish_reason"),
            "system_fingerprint": data.get("system_fingerprint"),
            "at_utc": datetime.now(timezone.utc).isoformat(),
        })
        return content, cost

    @staticmethod
    def _code(text: str) -> str:
        blocks = re.findall(r"```(?:python)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
        if blocks:
            return max(blocks, key=len).strip() + "\n"
        return text.strip() + "\n"

    @staticmethod
    def _parse_plan(text: str, requirement: str) -> list[dict[str, str]]:
        candidate = text.strip()
        candidate = re.sub(r"^```(?:json)?\s*|\s*```$", "", candidate, flags=re.IGNORECASE)
        try:
            obj = json.loads(candidate)
        except json.JSONDecodeError:
            return []
        assertions = obj.get("assertions", []) if isinstance(obj, dict) else []
        if not isinstance(assertions, list):
            return []
        # Deterministic evidence gate: discard any assertion lacking an exact
        # substring of the scenario. A claim about the spec is not a behavior oracle.
        kept = []
        for item in assertions:
            if not isinstance(item, dict):
                continue
            claim = item.get("claim")
            evidence = item.get("evidence")
            if isinstance(claim, str) and claim.strip() and isinstance(evidence, str) and evidence and evidence in requirement:
                kept.append({"claim": claim.strip(), "evidence": evidence})
        return kept

    @staticmethod
    def _parse_unquoted_plan(text: str) -> list[dict[str, str]]:
        candidate = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.IGNORECASE)
        try:
            obj = json.loads(candidate)
        except json.JSONDecodeError:
            return []
        assertions = obj.get("assertions", []) if isinstance(obj, dict) else []
        if not isinstance(assertions, list):
            return []
        return [{"claim": item["claim"].strip()} for item in assertions
                if isinstance(item, dict) and isinstance(item.get("claim"), str) and item["claim"].strip()]

    def generate_test(self, scenario_description: str, test_file_path: str,
                      test_dir_path: str, spec_path: str, reset_script_path: str,
                      service_base_url: str = "http://localhost:8000") -> float:
        spec = Path(spec_path).read_text(encoding="utf-8")
        common = f"""Natural-language requirement:\n{scenario_description}\n\nOpenAPI specification (authoritative for paths, methods, schemas, and request shapes):\n{spec}\n\nService URL: {service_base_url}\nUse pytest and requests. The output must be a complete, self-contained Python test file. Do not use environment variables, skip, or conditional skips. Do not query the service during generation."""
        service = Path(test_file_path).parents[2].name
        case_id = f"{service}-{Path(test_file_path).parents[0].name}-{self.model_id.replace('/', '_')}"
        if self.resume_failed_429:
            failure_path = self.trace_dir / "failures.jsonl"
            failures = [json.loads(line) for line in failure_path.read_text(encoding="utf-8").splitlines()] if failure_path.exists() else []
            failed_stages = {record.get("stage") for record in failures
                             if record.get("case_id") == case_id and record.get("status") == 429}
            if not failed_stages:
                return 0.0
            trace_path = self.trace_dir / f"{case_id}.jsonl"
            prior = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()] if trace_path.exists() else []
            prior_plans = [record for record in prior if record.get("stage") == "plan"]
            if "plan" in failed_stages:
                plan_prompt = """Extract candidate behavioral assertions from the requirement. Return JSON with exactly an `assertions` array; each item has `claim` and `evidence`. `evidence` MUST be an exact, contiguous substring copied verbatim from the natural-language requirement. The OpenAPI specification may guide operation and setup choices, but must not authorize behavioral assertions. Return JSON only.\n\n"""
                plan_text, plan_cost = self._call(plan_prompt + common, case_id, "plan")
            elif prior_plans:
                plan_text, plan_cost = prior_plans[-1]["response"], 0.0
            else:
                raise RuntimeError(f"No successful original assertion plan is available for {case_id}")
            assertions = self._parse_plan(plan_text, scenario_description)
            plan = json.dumps({"assertions": assertions}, ensure_ascii=False)
            code_prompt = """Generate one executable pytest test for the requirement and OpenAPI specification below. Use `requests`; output Python code only. The `planned_assertions` list is the only authority for expected-behavior assertions: do not make assertions about other behavior, even if the API schema suggests it. You may assert only structural preconditions needed for the test to run and behavior included in that list. If the list is empty, create a minimal test that exercises the relevant operation without inventing an outcome oracle. Use the requirement to choose the requested scenario and the OpenAPI specification only for operation/schema/setup details. Do not contact the service during generation.\n\n""" + common + "\n\nplanned_assertions:\n" + plan
            answer, code_cost = self._call(code_prompt, case_id, "planned_code")
            cost = plan_cost + code_cost
            code = self._code(answer)
            Path(test_dir_path).mkdir(parents=True, exist_ok=True)
            Path(test_file_path).write_text(code, encoding="utf-8")
            return cost
        if self.method == "direct":
            prompt = """You are an expert API tester who writes pytest tests to validate that API implementations follow their intended human-written requirements.
Your goal is to generate a complete, executable pytest test case based on the requirement description and OpenAPI specification provided below.

## Requirement:
{scenario_description}

## OpenAPI Specification:
{spec_content}

## Instructions (must follow exactly):
- Write a complete pytest test function that implements the scenario described above
- Use the requests library for HTTP calls
- Use pytest for testing
- The test MUST be completely self-contained - do NOT use environment variables or external configuration
- Hardcode all required values (API base URL should be {service_base_url}, use test credentials from the scenario or generate appropriate test data)
- Do NOT use pytest.skip() or conditional skipping based on external dependencies
- Make assertions SPECIFIC and STRICT - check status codes, response structure, data types, and actual values
- A well-designed test verifies the EXACT expected behavior, not just that "something" works

Generate ONLY the Python test code, no explanations.""".format(
                scenario_description=scenario_description,
                spec_content=spec,
                service_base_url=service_base_url,
            )
            answer, cost = self._call(prompt, case_id, "direct")
        else:
            if self.method == "quote-gated":
                plan_prompt = """Extract candidate behavioral assertions from the requirement. Return JSON with exactly an `assertions` array; each item has `claim` and `evidence`. `evidence` MUST be an exact, contiguous substring copied verbatim from the natural-language requirement. The OpenAPI specification may guide operation and setup choices, but must not authorize behavioral assertions. Return JSON only.\n\n"""
            else:
                plan_prompt = """Extract candidate behavioral assertions from the requirement. Return JSON with exactly an `assertions` array; each item has a `claim` field. Use the OpenAPI specification only to identify operations and construct setup data. Return JSON only.\n\n"""
            plan_text, plan_cost = self._call(plan_prompt + common, case_id, "plan")
            if self.method == "quote-gated":
                assertions = self._parse_plan(plan_text, scenario_description)
            else:
                assertions = self._parse_unquoted_plan(plan_text)
            plan = json.dumps({"assertions": assertions}, ensure_ascii=False)
            code_prompt = """Generate one executable pytest test for the requirement and OpenAPI specification below. Use `requests`; output Python code only. The `planned_assertions` list is the only authority for expected-behavior assertions: do not make assertions about other behavior, even if the API schema suggests it. You may assert only structural preconditions needed for the test to run and behavior included in that list. If the list is empty, create a minimal test that exercises the relevant operation without inventing an outcome oracle. Use the requirement to choose the requested scenario and the OpenAPI specification only for operation/schema/setup details. Do not contact the service during generation.\n\n""" + common + "\n\nplanned_assertions:\n" + plan
            answer, code_cost = self._call(code_prompt, case_id, "planned_code")
            cost = plan_cost + code_cost
        code = self._code(answer)
        Path(test_dir_path).mkdir(parents=True, exist_ok=True)
        Path(test_file_path).write_text(code, encoding="utf-8")
        return cost

    def get_test_command(self, test_file_path: str) -> str:
        return f'"{sys.executable}" -m pytest "{test_file_path}" -v --tb=short'


def run(args: argparse.Namespace) -> None:
    if not BENCHMARK.is_dir():
        raise FileNotFoundError(f"Expected public benchmark checkout at {BENCHMARK}")
    sys.path.insert(0, str(BENCHMARK))
    import scripts.run_mutation_benchmark as runner
    from src.config import REQUIREMENTS_DIR, SERVICES_DIR, get_service_config
    from scripts.run_mutation_benchmark import BenchmarkConfig, MutationBenchmark

    condition = f"{args.method}-{args.variant}"
    output_name = f"{args.model.replace('/', '_')}__{condition}"
    output_dir = OUT_ROOT / "runs" / output_name
    config_stem = output_name if args.phase == "all" else (
        f"{output_name}__phase-{args.phase.replace(',', '_')}"
        f"__services-{'_'.join(args.services)}"
    )
    if args.resume_failed_429:
        config_stem += "__resume-429"
    if "execute" in (args.phase.split(",") if args.phase != "all" else ["generate", "execute", "evaluate"]):
        config_stem += "__timeout-group-v2"
    runner.OUTPUT_DIR = OUT_ROOT / "runner-csv"  # upstream result CSV stays untouched
    tool = GroqRESTestTool(args.model, args.method, args.variant, resume_failed_429=args.resume_failed_429)
    config = BenchmarkConfig(
        tool_name=f"groq-{condition}",
        services=args.services,
        requirements=args.requirements,
        phases=(args.phase.split(",") if args.phase != "all" else ["generate", "execute", "evaluate"]),
        output_dir=output_dir,
        services_root=SERVICES_DIR,
        requirements_root=REQUIREMENTS_DIR,
        use_precise=args.variant == "precise",
        timeout=args.timeout,
    )
    (OUT_ROOT / "run_config").mkdir(parents=True, exist_ok=True)
    def file_sha256(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    source_files = [*sorted((BENCHMARK / "data" / "requirements").glob("*/*.json")),
                    *sorted((BENCHMARK / "services").glob("*/spec.json"))]
    source_digest = hashlib.sha256()
    for source_file in source_files:
        source_digest.update(source_file.relative_to(BENCHMARK).as_posix().encode("utf-8"))
        source_digest.update(source_file.read_bytes())
    try:
        upstream_commit = subprocess.run(
            ["git", "-C", str(BENCHMARK), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
    except Exception:
        upstream_commit = "unavailable"
    record = {
        "model": args.model, "method": args.method, "variant": args.variant,
        "resume_failed_429": args.resume_failed_429,
        "min_call_interval_seconds": tool.min_call_interval,
        "test_timeout_kills_process_group": True,
        "services": args.services, "requirements": args.requirements,
        "phases": args.phase.split(",") if args.phase != "all" else ["generate", "execute", "evaluate"],
        "temperature": 0, "completion_caps": COMPLETIONS,
        "prior_pilot_spend_usd": PRIOR_SPEND_USD,
        "hard_total_cap_usd": HARD_TOTAL_CAP_USD,
        "restestbench_commit": upstream_commit,
        "benchmark_input_sha256": source_digest.hexdigest(),
        "protocol_sha256": file_sha256(ROOT / "protocol-restestbench.md"),
        "runner_sha256": file_sha256(Path(__file__)),
        "python_version": sys.version,
        "started_utc": datetime.now(timezone.utc).isoformat(),
    }
    (OUT_ROOT / "run_config" / f"{config_stem}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    benchmark = MutationBenchmark(config, tool_instance=tool)
    # The public executor's shell timeout can leave a pytest descendant alive.
    # Replace only this execution method at runtime; the upstream checkout is
    # not edited, and successful test commands/outcomes are otherwise intact.
    benchmark.executor.execute_test = lambda test_file, timeout=60: execute_test_kill_process_tree(
        benchmark.executor.tool.get_test_command(str(test_file)), Path(test_file), timeout
    )
    # FastAPI's upstream compose file also defines a ~0.8 GB browser image that
    # is irrelevant to HTTP mutation testing. Start only its backend service
    # and declared dependencies; leave the upstream checkout unchanged.
    original_run_script = benchmark.service_manager._run_script

    def run_script(service_name: str, script_name: str, timeout: int = 60, show_output: bool | None = None) -> bool:
        if args.phase == "generate" and script_name in {"start.sh", "stop.sh", "reset.sh"}:
            return True
        if service_name == "fastapi" and script_name == "start.sh":
            working = benchmark.service_manager.get_working_path(service_name)
            completed = subprocess.run(
                ["docker", "compose", "up", "-d", "backend"], cwd=str(working),
                capture_output=not bool(show_output), text=True, timeout=timeout,
            )
            if completed.returncode != 0:
                print(f"FastAPI backend startup failed: {(completed.stderr or completed.stdout)[-1200:]}")
                return False
            return True
        return original_run_script(service_name, script_name, timeout=timeout, show_output=show_output)

    benchmark.service_manager._run_script = run_script
    original_reset_working_copy = benchmark.service_manager.reset_working_copy

    def reset_working_copy(service_name: str, source_subdir: str | None = None) -> None:
        if service_name != "todoapp":
            return original_reset_working_copy(service_name, source_subdir)
        # The .NET container compiles as root into host-mounted bin/obj caches.
        # Reset only source files; copying generated caches is semantically
        # irrelevant and can fail due container-owned cache-file permissions.
        service_config = get_service_config(service_name)
        subdir = source_subdir if source_subdir is not None else service_config.source_subdir
        original_dir = benchmark.service_manager.get_original_path(service_name)
        working_dir = benchmark.service_manager.get_working_path(service_name)
        original_src = original_dir / subdir if subdir else original_dir
        working_src = working_dir / subdir if subdir else working_dir
        if not original_src.exists() or not working_src.exists():
            print(f"  Warning: TodoApp source directory unavailable for reset: {original_src} or {working_src}")
            return
        for source_file in original_src.rglob("*"):
            if not source_file.is_file() or {"bin", "obj"}.intersection(source_file.parts):
                continue
            target_file = working_src / source_file.relative_to(original_src)
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_file, target_file)
            os.utime(target_file, None)

    benchmark.service_manager.reset_working_copy = reset_working_copy
    # Generation is specification-only by design; requiring a live SUT here
    # needlessly couples inference to container availability and can collide
    # with unrelated host ports. Real service startup remains mandatory for
    # execute/evaluate phases.
    if args.phase == "generate":
        benchmark.service_manager.start_service = lambda *a, **k: True
        benchmark.service_manager.is_service_healthy = lambda *a, **k: True
        benchmark.service_manager.stop_service = lambda *a, **k: None
        benchmark.service_manager.call_reset_script = lambda *a, **k: None
    results = benchmark.run_all()
    record.update({"finished_utc": datetime.now(timezone.utc).isoformat(),
                   "requests": tool.request_count, "actual_usd": round(tool.total_cost, 8),
                   "prompt_tokens": tool.total_prompt_tokens,
                   "completion_tokens": tool.total_completion_tokens,
                   "results": results})
    (OUT_ROOT / "run_config" / f"{config_stem}.json").write_text(json.dumps(record, indent=2, default=str) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, choices=sorted(MODEL_PRICES))
    parser.add_argument("--method", required=True, choices=["direct", "two-stage", "quote-gated"])
    parser.add_argument("--variant", required=True, choices=["precise", "vague"])
    parser.add_argument("--services", nargs="+", default=["fastapi", "nestjs-realworld", "todoapp"])
    parser.add_argument("--requirements", nargs="*", type=int, default=list(range(2, 64)),
                        help="Requirement IDs; default omits ID 1 per the frozen protocol")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--phase", choices=["all", "generate", "execute", "evaluate", "execute,evaluate"], default="all",
                        help="Run all benchmark phases, or resume a specific phase using saved artifacts")
    parser.add_argument("--resume-failed-429", action="store_true",
                        help="Make one documented recovery attempt for quote-gated Qwen HTTP 429 generation failures")
    args = parser.parse_args()
    if args.resume_failed_429 and not (
        args.method == "quote-gated" and args.model == "qwen/qwen3.8-27b"
        and args.variant == "precise" and args.phase == "generate" and args.services == ["fastapi"]
    ):
        parser.error("--resume-failed-429 is restricted to Qwen quote-gated precise FastAPI generation")
    run(args)


if __name__ == "__main__":
    main()
