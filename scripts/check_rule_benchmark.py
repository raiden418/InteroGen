from pathlib import Path

from interogen.benchmark import run_rule_benchmark

FIXTURE = Path("evaluation/fixtures/rule-baseline-v0.1.jsonl")


def main() -> None:
    result = run_rule_benchmark(FIXTURE)
    if result["case_count"] != 6:
        raise SystemExit(f"unexpected fixture count: {result['case_count']}")
    if result["domain_micro_f1"] != 1.0 or result["abstention_accuracy"] != 1.0:
        raise SystemExit("deterministic benchmark regression")
    print("deterministic benchmark gate passed (synthetic software fixture only)")


if __name__ == "__main__":
    main()
