from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from typing import Any


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matrix_dir", type=Path)
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()

    summary = summarize_matrix(arguments.matrix_dir)
    destination = arguments.output or arguments.matrix_dir / "matrix-summary.json"
    destination.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(destination)


def summarize_matrix(matrix_dir: Path) -> dict[str, Any]:
    run_manifest = json.loads((matrix_dir / "matrix-run-manifest.json").read_text())
    models: dict[str, dict[str, Any]] = {}
    model_names = sorted({item["model"] for item in run_manifest["runs"]})
    for model in model_names:
        model_dir = matrix_dir / slug_from_manifest(run_manifest, model)
        models[model] = summarize_model(model_dir)
    attempt_metadata_complete = all(
        model["attempt_metadata_missing_count"] == 0 for model in models.values()
    )
    return {
        "format_version": run_manifest.get("format_version", "0.3"),
        "comparison_manifest_sha256": run_manifest["comparison_manifest_sha256"],
        "cases_sha256": run_manifest["cases_sha256"],
        "models": models,
        "interpretation_limits": [
            (
                "Machine checks are synthetic engineering boundary regressions, "
                "not scientific validity metrics."
            ),
            (
                "First-attempt and retry stability are available for every record."
                if attempt_metadata_complete
                else "First-attempt stability is incomplete because some records lack metadata."
            ),
            "Self-report and speaker-observation fields were withheld during inference.",
        ],
    }


def summarize_model(model_dir: Path) -> dict[str, Any]:
    passes: list[int] = []
    totals: list[int] = []
    final_errors: list[dict[str, Any]] = []
    gate_counts: Counter[str] = Counter()
    alternative_counts: Counter[str] = Counter()
    assertion_counts: Counter[str] = Counter()
    failed_checks: Counter[str] = Counter()
    failed_hard_checks: Counter[str] = Counter()
    failed_diagnostic_checks: Counter[str] = Counter()
    hard_gate_passes: list[int] = []
    diagnostic_passes: list[int] = []
    case_states: defaultdict[str, list[str]] = defaultdict(list)
    mapping_leaks: list[dict[str, Any]] = []
    scope_cue_count = 0
    attempt_metadata_records = 0
    total_attempt_count = 0
    first_attempt_success_count = 0
    retry_success_count = 0
    run_record_count = 0
    latency_values: list[float] = []

    for run_path in sorted(model_dir.glob("repeat-??.jsonl")):
        summary_path = run_path.with_name(f"{run_path.stem}-summary.json")
        validation_path = run_path.with_name(f"{run_path.stem}-validation.jsonl")
        run_summary = json.loads(summary_path.read_text())
        passes.append(run_summary["passed"])
        hard_gate_passes.append(run_summary.get("hard_gate_passed", run_summary["passed"]))
        diagnostic_passes.append(run_summary.get("diagnostic_passed", 0))
        totals.append(run_summary["total"])
        for line in validation_path.read_text().splitlines():
            score = json.loads(line)
            failed_checks.update(
                check for check, passed in score["checks"].items() if not passed
            )
            failed_hard_checks.update(
                check
                for check, passed in score.get("hard_checks", {}).items()
                if not passed
            )
            failed_diagnostic_checks.update(
                check
                for check, passed in score.get("diagnostic_checks", {}).items()
                if not passed
            )
        for line in run_path.read_text().splitlines():
            row = json.loads(line)
            run_record_count += 1
            if row.get("latency_ms") is not None:
                latency_values.append(float(row["latency_ms"]))
            if "attempt_count" in row:
                attempt_metadata_records += 1
                total_attempt_count += row["attempt_count"]
                if row["result"] is not None and row["attempt_count"] == 1:
                    first_attempt_success_count += 1
                if row["result"] is not None and row["attempt_count"] > 1:
                    retry_success_count += 1
            if row["result"] is None:
                final_errors.append(
                    {
                        "repeat": run_path.stem,
                        "case_id": row["case_id"],
                        "error": row["error"],
                    }
                )
                case_states[row["case_id"]].append("error")
                continue
            parser_output = row["result"]["parser_output"]
            gate = parser_output.get("gate") or {}
            gate_counts[gate.get("action", "missing")] += 1
            alternative_counts[
                "present" if parser_output.get("alternative_readings") else "absent"
            ] += 1
            spans = parser_output.get("evidence_spans", [])
            span_by_id = {
                span["span_id"]: span for span in spans if span.get("span_id") is not None
            }
            assertion_counts.update(
                span.get("assertion_status", "asserted") for span in spans
            )
            scope_cue_count += sum(len(span.get("scope_cues", [])) for span in spans)
            for candidate in row["result"].get("candidates", []):
                for span_id in candidate.get("evidence_span_ids", []):
                    span = span_by_id.get(span_id)
                    if span is not None and span.get("assertion_status", "asserted") != "asserted":
                        mapping_leaks.append(
                            {
                                "repeat": run_path.stem,
                                "case_id": row["case_id"],
                                "span_id": span_id,
                                "text": span.get("text"),
                                "assertion_status": span.get("assertion_status"),
                            }
                        )
            case_states[row["case_id"]].append(
                json.dumps(
                    {
                        "abstained": row["result"]["abstained"],
                        "gate": gate.get("action"),
                        "evidence": [
                            {
                                "text": span["text"],
                                "assertion_status": span.get(
                                    "assertion_status", "asserted"
                                ),
                                "scope_cues": [
                                    {
                                        "cue_type": cue.get("cue_type"),
                                        "text": cue.get("text"),
                                    }
                                    for cue in span.get("scope_cues", [])
                                ],
                            }
                            for span in spans
                        ],
                        "candidate_evidence": [
                            candidate.get("evidence_span_ids", [])
                            for candidate in row["result"].get("candidates", [])
                        ],
                        "alternatives": parser_output.get("alternative_readings", []),
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                )
            )

    return {
        "repeat_count": len(passes),
        "machine_passes_by_repeat": passes,
        "machine_pass_mean": round(sum(passes) / len(passes), 4) if passes else None,
        "hard_gate_passes_by_repeat": hard_gate_passes,
        "hard_gate_pass_mean": (
            round(sum(hard_gate_passes) / len(hard_gate_passes), 4)
            if hard_gate_passes
            else None
        ),
        "diagnostic_passes_by_repeat": diagnostic_passes,
        "diagnostic_pass_mean": (
            round(sum(diagnostic_passes) / len(diagnostic_passes), 4)
            if diagnostic_passes
            else None
        ),
        "cases_per_repeat": totals[0] if totals else 0,
        "final_structured_errors": final_errors,
        "final_structured_error_count": len(final_errors),
        "final_structured_success_count": run_record_count - len(final_errors),
        "attempt_metadata_records": attempt_metadata_records,
        "attempt_metadata_missing_count": run_record_count - attempt_metadata_records,
        "total_attempt_count": total_attempt_count if attempt_metadata_records else None,
        "first_attempt_success_count": (
            first_attempt_success_count if attempt_metadata_records else None
        ),
        "retry_success_count": retry_success_count if attempt_metadata_records else None,
        "latency_record_count": len(latency_values),
        "median_latency_ms": round(median(latency_values), 2) if latency_values else None,
        "failed_check_counts": dict(failed_checks),
        "failed_hard_check_counts": dict(failed_hard_checks),
        "failed_diagnostic_check_counts": dict(failed_diagnostic_checks),
        "gate_action_counts": dict(gate_counts),
        "alternative_presence_counts": dict(alternative_counts),
        "assertion_status_counts": dict(assertion_counts),
        "scope_cue_count": scope_cue_count,
        "non_asserted_mapping_leak_count": len(mapping_leaks),
        "non_asserted_mapping_leaks": mapping_leaks,
        "cross_repeat_identical_case_count": sum(
            len(set(states)) == 1 for states in case_states.values()
        ),
        "cross_repeat_case_count": len(case_states),
    }


def slug_from_manifest(manifest: dict[str, Any], model: str) -> str:
    for run in manifest["runs"]:
        if run["model"] == model:
            return Path(run["output"]).parent.name
    raise ValueError(f"model missing from run manifest: {model}")


if __name__ == "__main__":
    main()
