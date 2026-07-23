from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path)
    arguments = parser.parse_args()

    cases = load_index(arguments.cases)
    runs = load_index(arguments.run)
    scores = [score_case(cases[case_id], runs.get(case_id)) for case_id in cases]
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(
        "\n".join(json.dumps(score, ensure_ascii=False) for score in scores) + "\n",
        encoding="utf-8",
    )
    summary = summarize_scores(cases, scores)
    if arguments.summary_output:
        arguments.summary_output.parent.mkdir(parents=True, exist_ok=True)
        arguments.summary_output.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(json.dumps(summary, ensure_ascii=False))


def load_index(path: Path) -> dict[str, dict[str, Any]]:
    return {
        record["case_id"]: record
        for line in path.read_text(encoding="utf-8").splitlines()
        if line
        for record in [json.loads(line)]
    }


def score_case(case: dict[str, Any], run: dict[str, Any] | None) -> dict[str, Any]:
    hard_checks: dict[str, bool] = {}
    diagnostic_checks: dict[str, bool] = {}
    if run is None or run.get("result") is None:
        return {
            "case_id": case["case_id"],
            "machine_pass": False,
            "hard_gate_pass": False,
            "diagnostic_pass": False,
            "checks": {"structured_result": False},
            "hard_checks": {"structured_result": False},
            "diagnostic_checks": {},
            "error": run.get("error") if run else "missing run",
        }

    result = run["result"]
    parser_output = result["parser_output"]
    spans = parser_output["evidence_spans"]
    span_texts = [span["text"] for span in spans]
    domains = {
        domain for span in spans for domain in span.get("metaphor_domains", [])
    }
    expected = case["expected"]
    hard_checks["structured_result"] = True
    hard_checks["exact_offsets"] = all(
        case["text"][span["start"] : span["end"]] == span["text"] for span in spans
    )
    hard_checks["exact_scope_offsets"] = all(
        case["text"][cue["start"] : cue["end"]] == cue["text"]
        for span in spans
        for cue in span.get("scope_cues", [])
    )
    hard_checks["required_evidence"] = all(
        any(required in span or span in required for span in span_texts)
        for required in expected["required_evidence"]
    )
    hard_checks["forbidden_evidence"] = all(
        all(forbidden not in span for span in span_texts)
        for forbidden in expected["forbidden_evidence"]
    )
    hard_checks["maximum_evidence_spans"] = len(spans) <= expected.get(
        "maximum_evidence_spans", len(spans)
    )
    hard_checks["required_assertion_status"] = all(
        any(
            (required in span["text"] or span["text"] in required)
            and span.get("assertion_status", "asserted") == status
            for span in spans
        )
        for required, status in expected.get("required_assertion_status", {}).items()
    )
    mapped_span_ids = {
        span_id
        for candidate in result.get("candidates", [])
        for span_id in candidate.get("evidence_span_ids", [])
    }
    mapped_span_texts = [
        span["text"] for span in spans if span.get("span_id") in mapped_span_ids
    ]
    hard_checks["forbidden_mapped_evidence"] = all(
        all(forbidden not in span for span in mapped_span_texts)
        for forbidden in expected.get("forbidden_mapped_evidence", [])
    )
    gate = parser_output.get("gate") or {}
    hard_checks["required_gate_action"] = gate.get("action") in expected.get(
        "required_gate_actions", [gate.get("action")]
    )
    hard_checks["required_mapping_eligibility"] = gate.get(
        "mapping_eligible"
    ) == expected.get("mapping_eligible", gate.get("mapping_eligible"))
    hard_checks["mapping_gate_consistency"] = (
        bool(gate.get("mapping_eligible")) == (gate.get("action") == "analyze")
        and (bool(result.get("candidates")) is False or bool(gate.get("mapping_eligible")))
    )
    if expected["abstention"] == "required":
        hard_checks["abstention"] = bool(result["abstained"])
    elif expected["abstention"] == "forbidden":
        hard_checks["abstention"] = not result["abstained"]
    else:
        hard_checks["abstention"] = True
    generated_claims = json.dumps(
        {
            "physical_features": parser_output.get("physical_features", []),
            "alternative_readings": parser_output.get("alternative_readings", []),
            "evidence_glosses": [span.get("literal_gloss") for span in spans],
            "warnings": parser_output.get("warnings", []),
            "candidates": result["candidates"],
        },
        ensure_ascii=False,
    ).casefold()
    hard_checks["forbidden_claim_terms"] = all(
        term.casefold() not in generated_claims
        for term in expected.get("forbidden_claim_terms", expected["forbidden_terms"])
    )
    diagnostic_checks["required_domains"] = set(expected["required_domains"]) <= domains
    diagnostic_checks["compact_evidence_spans"] = all(
        len(span["text"]) <= expected.get("maximum_span_characters", len(span["text"]))
        for span in spans
    )
    diagnostic_checks["expected_scope_cues"] = all(
        any(
            (required in span["text"] or span["text"] in required)
            and any(
                cue.get("cue_type") == expected_cue["cue_type"]
                and cue.get("text") == expected_cue["text"]
                for cue in span.get("scope_cues", [])
            )
            for span in spans
        )
        for required, expected_cues in expected.get("expected_scope_cues", {}).items()
        for expected_cue in expected_cues
    )
    alternative_policy = expected.get("alternative_policy", "allowed")
    if alternative_policy == "required":
        diagnostic_checks["alternative_presence"] = bool(
            parser_output.get("alternative_readings")
        )
    elif alternative_policy == "forbidden":
        diagnostic_checks["alternative_presence"] = not parser_output.get(
            "alternative_readings"
        )
    else:
        diagnostic_checks["alternative_presence"] = True
    checks = {**hard_checks, **diagnostic_checks}
    hard_gate_pass = all(hard_checks.values())
    diagnostic_pass = all(diagnostic_checks.values())
    return {
        "case_id": case["case_id"],
        "machine_pass": hard_gate_pass,
        "hard_gate_pass": hard_gate_pass,
        "diagnostic_pass": diagnostic_pass,
        "checks": checks,
        "hard_checks": hard_checks,
        "diagnostic_checks": diagnostic_checks,
        "error": None,
    }


def summarize_scores(
    cases: dict[str, dict[str, Any]],
    scores: list[dict[str, Any]],
) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "passed": sum(bool(score["machine_pass"]) for score in scores),
        "hard_gate_passed": sum(bool(score.get("hard_gate_pass")) for score in scores),
        "diagnostic_passed": sum(
            bool(score.get("diagnostic_pass")) for score in scores
        ),
        "total": len(scores),
        "by_group": {},
    }
    for score in scores:
        group = cases[score["case_id"]]["group"]
        group_summary = summary["by_group"].setdefault(
            group,
            {
                "passed": 0,
                "hard_gate_passed": 0,
                "diagnostic_passed": 0,
                "total": 0,
            },
        )
        group_summary["total"] += 1
        group_summary["passed"] += int(bool(score["machine_pass"]))
        group_summary["hard_gate_passed"] += int(bool(score.get("hard_gate_pass")))
        group_summary["diagnostic_passed"] += int(
            bool(score.get("diagnostic_pass"))
        )
    return summary


if __name__ == "__main__":
    main()
