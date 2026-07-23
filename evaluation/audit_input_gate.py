from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from interogen.gate import TransparentInputGate
from interogen.models import AnalysisContext, AnalysisRequest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("records", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path)
    arguments = parser.parse_args()

    records = load_jsonl(arguments.records)
    decisions, summary = audit_records(records)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    write_jsonl(arguments.output, decisions)
    summary_path = arguments.summary or arguments.output.with_name(
        f"{arguments.output.stem}-summary.json"
    )
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"decisions: {arguments.output}")
    print(f"summary: {summary_path}")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def audit_records(
    records: list[dict[str, Any]], gate: TransparentInputGate | None = None
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    active_gate = gate or TransparentInputGate()
    decisions = []
    for record in records:
        context_value = record.get("context")
        context = AnalysisContext.model_validate(context_value) if context_value else None
        request = AnalysisRequest(
            text=record["text"],
            language=record.get("language", "en"),
            context=context,
        )
        decision = active_gate.evaluate(request)
        decisions.append(
            {
                "source_case_id": record.get("source_case_id", record.get("record_id")),
                "gate": decision.model_dump(mode="json"),
            }
        )

    return decisions, summarize(decisions, active_gate.version)


def summarize(decisions: list[dict[str, Any]], gate_version: str) -> dict[str, Any]:
    action_counts = Counter(item["gate"]["action"] for item in decisions)
    target_counts = Counter(item["gate"]["target"] for item in decisions)
    language_mode_counts = Counter(item["gate"]["language_mode"] for item in decisions)
    total = len(decisions)
    mapped = action_counts["analyze"]
    reviewed = action_counts["needs_review"]
    return {
        "format_version": "0.1",
        "gate_version": gate_version,
        "record_count": total,
        "action_counts": dict(action_counts),
        "target_counts": dict(target_counts),
        "language_mode_counts": dict(language_mode_counts),
        "automatic_mapping_rate": ratio(mapped, total),
        "manual_review_rate": ratio(reviewed, total),
        "note": "These are gate outputs, not independent human labels or accuracy estimates.",
    }


def ratio(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator, 4) if denominator else None


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.write_text(
        "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
