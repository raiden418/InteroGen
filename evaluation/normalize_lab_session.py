from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from interogen.models import LanguageEvidenceFeedback, SelfReport


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("export", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path)
    arguments = parser.parse_args()

    payload = json.loads(arguments.export.read_text(encoding="utf-8"))
    records, summary = normalize_export(payload)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(
        "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records),
        encoding="utf-8",
    )
    summary_path = arguments.summary or arguments.output.with_name(
        f"{arguments.output.stem}-summary.json"
    )
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"records: {arguments.output}")
    print(f"summary: {summary_path}")


def normalize_export(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    source_version = str(payload.get("format_version", "0.1"))
    runs = payload.get("runs") if payload.get("export_scope") == "session" else [payload]
    if not isinstance(runs, list):
        raise ValueError("session export must contain a runs array")

    records = [normalize_run(run, source_version) for run in runs]
    flags = Counter(flag for record in records for flag in record["normalization_flags"])
    roles = Counter(record["feedback"]["respondent_role"] for record in records)
    bases = Counter(
        report["report_basis"] or "missing"
        for record in records
        if (report := record["feedback"].get("self_report")) is not None
    )
    return records, {
        "format_version": "0.2",
        "source_format_version": source_version,
        "record_count": len(records),
        "respondent_role_counts": dict(roles),
        "self_report_basis_counts": dict(bases),
        "normalization_flag_counts": dict(flags),
        "note": "Missing uncertainty fields remain unknown and are never imputed as reliable.",
    }


def normalize_run(run: dict[str, Any], source_version: str) -> dict[str, Any]:
    raw_feedback = dict(run.get("feedback") or {})
    flags: list[str] = []
    if "interpretation_correction" not in raw_feedback and "speaker_correction" in raw_feedback:
        raw_feedback["interpretation_correction"] = raw_feedback.pop("speaker_correction")
        flags.append("legacy_correction_field_migrated")
    raw_feedback.setdefault("respondent_role", "unclear")
    if raw_feedback["respondent_role"] == "unclear":
        flags.append("respondent_role_missing")

    report = raw_feedback.get("self_report")
    if report is not None:
        report = dict(report)
        for key in ("report_basis", "dimension_confidence", "expression_fit", "uncertainty_note"):
            report.setdefault(key, None)
        raw_feedback["self_report"] = report
        if report["report_basis"] is None:
            flags.append("self_report_basis_missing")
        if report["dimension_confidence"] is None:
            flags.append("dimension_confidence_missing")
        if report["expression_fit"] is None:
            flags.append("expression_fit_missing")
        if raw_feedback["respondent_role"] not in {
            "original_speaker",
            "author_retrospective",
        }:
            flags.append("self_report_from_non_speaker_role")

    if "self_report_from_non_speaker_role" in flags:
        feedback_payload = LanguageEvidenceFeedback.model_validate(
            {**raw_feedback, "self_report": None}
        ).model_dump(mode="json")
        feedback_payload["self_report"] = SelfReport.model_validate(report).model_dump(
            mode="json"
        )
    else:
        feedback_payload = LanguageEvidenceFeedback.model_validate(raw_feedback).model_dump(
            mode="json"
        )
    return {
        "format_version": "0.2",
        "source_format_version": source_version,
        "run_id": run.get("run_id"),
        "standard_id": run.get("standard_id"),
        "request": run.get("request"),
        "result": run.get("result"),
        "feedback": feedback_payload,
        "normalization_flags": flags,
    }


if __name__ == "__main__":
    main()
