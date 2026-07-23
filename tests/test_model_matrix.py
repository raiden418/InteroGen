import json
from pathlib import Path

from evaluation.run_local_model_cases import run_case_with_retries
from evaluation.run_model_matrix import build_execution_plan, write_run_manifest
from interogen.models import AnalysisRequest
from interogen.parsers.base import ParserError


class StubResult:
    def model_dump(self, *, mode: str) -> dict:
        assert mode == "json"
        return {"status": "ok"}


class SequenceEngine:
    def __init__(self, outcomes: list[ParserError | StubResult]) -> None:
        self.outcomes = outcomes
        self.calls = 0

    def analyze(self, request: AnalysisRequest) -> StubResult:
        assert request.text == "synthetic text"
        outcome = self.outcomes[self.calls]
        self.calls += 1
        if isinstance(outcome, ParserError):
            raise outcome
        return outcome


def manifest() -> dict:
    return {
        "fixed_conditions": {"required_repeats": 3},
        "models": [
            {"role": "baseline", "model": "interogen-qwen3:4b-q4"},
            {"role": "primary_challenger", "model": "qwen3.5:9b"},
            {"role": "capacity_control", "model": "qwen3:14b"},
        ],
    }


def test_matrix_builds_stable_model_repeat_plan(tmp_path: Path) -> None:
    cases = tmp_path / "cases.jsonl"
    cases.write_text('{"case_id":"one"}\n', encoding="utf-8")

    plan = build_execution_plan(manifest(), cases, tmp_path / "runs", "http://local/v1", 3)

    assert len(plan) == 9
    assert plan[3]["model"] == "qwen3.5:9b"
    assert plan[3]["output"].endswith("qwen3.5-9b/repeat-01.jsonl")
    assert plan[3]["command"][plan[3]["command"].index("--temperature") + 1] == "0.1"
    assert "--restart" in plan[3]["command"]


def test_matrix_can_select_one_role_and_hash_inputs(tmp_path: Path) -> None:
    cases = tmp_path / "cases.jsonl"
    config = tmp_path / "comparison.json"
    cases.write_text('{"case_id":"one"}\n', encoding="utf-8")
    config.write_text(json.dumps(manifest()), encoding="utf-8")
    output_dir = tmp_path / "runs"
    plan = build_execution_plan(
        manifest(), cases, output_dir, "http://local/v1", 2, {"primary_challenger"}
    )

    write_run_manifest(output_dir, config, cases, plan)
    run_manifest = json.loads((output_dir / "matrix-run-manifest.json").read_text())

    assert len(plan) == 2
    assert run_manifest["planned_run_count"] == 2
    assert len(run_manifest["cases_sha256"]) == 64

    baseline = build_execution_plan(
        manifest(), cases, output_dir, "http://local/v1", 1, {"baseline"}
    )
    write_run_manifest(output_dir, config, cases, baseline)
    merged_manifest = json.loads((output_dir / "matrix-run-manifest.json").read_text())

    assert merged_manifest["planned_run_count"] == 3
    assert {item["model"] for item in merged_manifest["runs"]} == {
        "interogen-qwen3:4b-q4",
        "qwen3.5:9b",
    }


def test_case_runner_retries_transient_error_and_keeps_attempt_metadata() -> None:
    engine = SequenceEngine([ParserError("temporary", retryable=True), StubResult()])

    record = run_case_with_retries(
        engine,
        AnalysisRequest(text="synthetic text", language="en"),
        case_id="LM-TEST",
        model_id="test-model",
        inference_settings={"temperature": 0.0},
        retries=2,
        retry_delay=0,
    )

    assert engine.calls == 2
    assert record["result"] == {"status": "ok"}
    assert record["attempt_count"] == 2
    assert record["retry_count"] == 1
    assert record["attempt_errors"] == ["temporary"]
    assert len(record["attempt_latency_ms"]) == 2
    assert record["latency_ms"] == round(sum(record["attempt_latency_ms"]), 2)


def test_case_runner_stops_on_deterministic_error_and_keeps_raw_output() -> None:
    engine = SequenceEngine(
        [ParserError("invalid schema", raw_output='{"invalid": true}'), StubResult()]
    )

    record = run_case_with_retries(
        engine,
        AnalysisRequest(text="synthetic text", language="en"),
        case_id="LM-TEST",
        model_id="test-model",
        inference_settings={"temperature": 0.0},
        retries=2,
        retry_delay=0,
    )

    assert engine.calls == 1
    assert record["result"] is None
    assert record["attempt_count"] == 1
    assert record["retry_count"] == 0
    assert record["retryable_error"] is False
    assert record["invalid_raw_outputs"] == [
        {"attempt": 1, "output": '{"invalid": true}'}
    ]
