from pathlib import Path

from interogen.benchmark import run_rule_benchmark


def test_rule_benchmark_is_reproducible() -> None:
    fixture = Path(__file__).parents[1] / "evaluation" / "fixtures" / "rule-baseline-v0.1.jsonl"
    result = run_rule_benchmark(fixture)

    assert result["case_count"] == 6
    assert result["domain_micro_f1"] == 1
    assert result["abstention_accuracy"] == 1
