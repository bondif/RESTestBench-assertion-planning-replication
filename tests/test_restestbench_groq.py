import sys
import json
import os
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from restestbench_groq import GroqRESTestTool, execute_test_kill_process_tree
from analyze_restestbench import complete_requirement_roster, failure_class


def test_missing_requirement_evaluation_is_zero_scored_not_dropped():
    existing = {("fastapi", 2): {"requirement_id": 2, "all_mutant_score_fraction": 0.5}}
    roster = {"fastapi": {2: 2, 3: 4}}
    rows = complete_requirement_roster(existing, roster, "qwen_qwen3.8-27b", "direct", "vague")
    assert len(rows) == 2
    assert rows[("fastapi", 3)]["num_mutants"] == 4
    assert rows[("fastapi", 3)]["all_mutant_score_fraction"] == 0.0
    assert rows[("fastapi", 3)]["passes_on_valid"] is False
    assert rows[("fastapi", 3)]["syntax_valid"] is False


def test_quote_gate_accepts_only_verbatim_requirement_evidence():
    requirement = "The API returns status 201 and a generated identifier."
    plan = (
        '{"assertions": ['
        '{"claim":"status is 201","evidence":"returns status 201"},'
        '{"claim":"response has a name","evidence":"name is present"}]}'
    )
    assert GroqRESTestTool._parse_plan(plan, requirement) == [
        {"claim": "status is 201", "evidence": "returns status 201"}
    ]


def test_quote_gate_rejects_malformed_plan():
    assert GroqRESTestTool._parse_plan("not JSON", "some requirement") == []


def test_unquoted_plan_keeps_valid_claims_without_evidence_gate():
    plan = '{"assertions":[{"claim":"the response contains an id"},{"claim":""}]}'
    assert GroqRESTestTool._parse_unquoted_plan(plan) == [
        {"claim": "the response contains an id"}
    ]


def test_code_fence_is_removed_without_other_rewriting():
    assert GroqRESTestTool._code("```python\ndef test_api():\n    assert True\n```") == (
        "def test_api():\n    assert True\n"
    )


def _resume_tool(tmp_path, failed_stage, prior_plan=None):
    tool = GroqRESTestTool.__new__(GroqRESTestTool)
    tool.resume_failed_429 = True
    tool.method = "quote-gated"
    tool.variant = "precise"
    tool.model_id = "qwen/qwen3.8-27b"
    tool.trace_dir = tmp_path / "traces"
    tool.min_call_interval = 0
    tool.last_call_started = 0
    generated = tmp_path / "service" / "generated" / "req_2"
    generated.mkdir(parents=True)
    case_id = f"{generated.parents[1].name}-{generated.name}-qwen_qwen3.8-27b"
    tool.trace_dir.mkdir(parents=True)
    (tool.trace_dir / "failures.jsonl").write_text(
        json.dumps({"case_id": case_id, "stage": failed_stage, "status": 429}) + "\n",
        encoding="utf-8",
    )
    if prior_plan is not None:
        (tool.trace_dir / f"{case_id}.jsonl").write_text(
            json.dumps({"case_id": case_id, "stage": "plan", "response": prior_plan}) + "\n",
            encoding="utf-8",
        )
    spec = tmp_path / "spec.json"
    spec.write_text("{}", encoding="utf-8")
    test_file = generated / "test.py"
    test_file.write_text("# previous failure placeholder\n", encoding="utf-8")
    return tool, case_id, spec, generated, test_file


def test_429_code_recovery_reuses_original_plan_and_retries_only_code(tmp_path):
    plan = '{"assertions":[{"claim":"returns 201","evidence":"returns 201"}]}'
    tool, case_id, spec, generated, test_file = _resume_tool(tmp_path, "planned_code", plan)
    calls = []

    def fake_call(prompt, seen_case_id, stage):
        calls.append((seen_case_id, stage, prompt))
        return "def test_api():\n    assert True\n", 0.01

    tool._call = fake_call
    cost = tool.generate_test("The API returns 201", str(test_file), str(generated), str(spec), "")
    assert cost == 0.01
    assert [stage for _, stage, _ in calls] == ["planned_code"]
    assert json.loads(calls[0][2].split("planned_assertions:\n", 1)[1]) == {
        "assertions": [{"claim": "returns 201", "evidence": "returns 201"}]
    }
    assert "# previous failure" not in test_file.read_text(encoding="utf-8")


def test_429_plan_recovery_retries_plan_then_code_once(tmp_path):
    tool, _case_id, spec, generated, test_file = _resume_tool(tmp_path, "plan")
    calls = []

    def fake_call(prompt, seen_case_id, stage):
        calls.append(stage)
        if stage == "plan":
            return '{"assertions":[{"claim":"returns 201","evidence":"returns 201"}]}', 0.02
        return "def test_api():\n    assert True\n", 0.03

    tool._call = fake_call
    cost = tool.generate_test("The API returns 201", str(test_file), str(generated), str(spec), "")
    assert calls == ["plan", "planned_code"]
    assert cost == 0.05
    assert test_file.read_text(encoding="utf-8").startswith("def test_api():")


def test_execution_diagnostics_separate_infrastructure_and_assertion_failures():
    assert failure_class({"return_code": 1, "output": "requests.exceptions.ConnectionError: refused"}) == "connection_or_service_unavailable"
    assert failure_class({"return_code": 1, "output": "AssertionError: expected 201"}) == "assertion_failure"
    assert failure_class({"return_code": -1, "output": "Test timed out"}) == "timeout"


def test_concurrent_budget_reservations_are_serialized(tmp_path):
    tool = GroqRESTestTool.__new__(GroqRESTestTool)
    tool.budget_file = tmp_path / "groq_budget.json"
    tool.budget_file.write_text(json.dumps({
        "prior_pilot_spend_usd": 0.0,
        "experiment_actual_usd": 0.0,
        "reserved_usd": 0.0,
        "hard_total_cap_usd": 1.5,
    }), encoding="utf-8")
    errors = []

    def reserve():
        try:
            tool._budget(reserve=1.0)
        except RuntimeError as error:
            errors.append(str(error))

    threads = [threading.Thread(target=reserve) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    state = json.loads(tool.budget_file.read_text(encoding="utf-8"))
    assert state["reserved_usd"] == 1.0
    assert len(errors) == 1


def test_timed_out_test_kills_its_process_group(tmp_path):
    command = (
        f'"{sys.executable}" -c '
        '"import os,time; print(os.getpid(), flush=True); time.sleep(30)"'
    )
    passed, output, return_code, duration_ms = execute_test_kill_process_tree(
        command, tmp_path / "test.py", timeout=1
    )
    assert not passed
    assert "timed out after 1s" in output
    assert return_code == -1
    assert duration_ms == 1000.0
    child_pid = int(output.splitlines()[1])
    try:
        os.kill(child_pid, 0)
    except ProcessLookupError:
        pass
    else:
        raise AssertionError(f"timed-out pytest child {child_pid} survived")
