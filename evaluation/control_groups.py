from __future__ import annotations

from collections.abc import Iterable
from typing import Any

CONTROL_CONTRACT_VERSION = "0.1"

GLINER_LABELS = [
    "body sensation",
    "spatial image",
    "temperature image",
    "weight image",
    "pressure or constraint image",
    "movement image",
    "material or texture image",
]

HITZ_METAPHOR_LABELS = {
    "B-METAPHOR": "B",
    "I-METAPHOR": "I",
    "LABEL_0": "B",
    "LABEL_1": "I",
}


def normalize_gliner_spans(text: str, raw_spans: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize GLiNER output without converting labels into InteroGen hypotheses."""
    normalized = []
    for raw in raw_spans:
        span = _canonical_span(
            text,
            raw.get("start"),
            raw.get("end"),
            label=str(raw.get("label", "unlabelled")),
            score=raw.get("score"),
        )
        if span is not None:
            normalized.append(span)
    return _deduplicate_spans(normalized)


def normalize_hitz_spans(text: str, raw_tokens: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge the HiTZ model's B/I metaphor tokens using source-text offsets."""
    merged: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    for raw in sorted(raw_tokens, key=lambda item: (item.get("start", -1), item.get("end", -1))):
        raw_label = str(raw.get("entity", raw.get("entity_group", ""))).upper()
        bio_label = HITZ_METAPHOR_LABELS.get(raw_label)
        if bio_label is None:
            continue
        token = _canonical_span(
            text,
            raw.get("start"),
            raw.get("end"),
            label="metaphor",
            score=raw.get("score"),
        )
        if token is None:
            continue

        can_extend = (
            current is not None and bio_label == "I" and token["start"] <= current["end"] + 1
        )
        if not can_extend:
            if current is not None:
                merged.append(_finish_hitz_span(text, current))
            current = {
                "start": token["start"],
                "end": token["end"],
                "scores": [token["score"]],
            }
            continue

        current["end"] = token["end"]
        current["scores"].append(token["score"])

    if current is not None:
        merged.append(_finish_hitz_span(text, current))
    return _deduplicate_spans(merged)


def score_control_case(case: dict[str, Any], run: dict[str, Any] | None) -> dict[str, Any]:
    """Score evidence discovery only; this deliberately does not produce a pass/fail verdict."""
    if run is None:
        return {"case_id": case["case_id"], "status": "missing", "error": "missing run"}
    if run.get("status") != "ok":
        return {
            "case_id": case["case_id"],
            "status": run.get("status", "error"),
            "error": run.get("error"),
        }

    text = case["text"]
    spans = run.get("spans", [])
    expected = case["expected"]
    required_ranges = [
        ranges
        for phrase in expected.get("required_evidence", [])
        for ranges in [_phrase_ranges(text, phrase)]
    ]
    detected_ranges = [(span["start"], span["end"]) for span in spans]
    item_coverages = [_range_group_coverage(ranges, detected_ranges) for ranges in required_ranges]
    forbidden_hits = sorted(
        {
            forbidden
            for forbidden in expected.get("forbidden_evidence", [])
            if any(forbidden in span["text"] or span["text"] in forbidden for span in spans)
        }
    )
    expects_no_evidence = expected.get("maximum_evidence_spans") == 0

    return {
        "case_id": case["case_id"],
        "status": "ok",
        "group": case.get("group"),
        "exact_offsets": all(text[span["start"] : span["end"]] == span["text"] for span in spans),
        "predicted_span_count": len(spans),
        "required_item_count": len(required_ranges),
        "required_items_touched": sum(coverage > 0 for coverage in item_coverages),
        "required_item_coverages": [round(value, 4) for value in item_coverages],
        "required_character_recall": round(
            sum(item_coverages) / len(item_coverages) if item_coverages else 1.0,
            4,
        ),
        "forbidden_evidence_hits": forbidden_hits,
        "no_evidence_control": expects_no_evidence,
        "no_evidence_control_clean": not spans if expects_no_evidence else None,
    }


def summarize_control_scores(scores: list[dict[str, Any]]) -> dict[str, Any]:
    ok = [score for score in scores if score.get("status") == "ok"]
    with_required = [score for score in ok if score["required_item_count"]]
    no_evidence = [score for score in ok if score["no_evidence_control"]]
    return {
        "contract_version": CONTROL_CONTRACT_VERSION,
        "total": len(scores),
        "completed": len(ok),
        "skipped": sum(score.get("status") == "skipped" for score in scores),
        "errors_or_missing": sum(score.get("status") not in {"ok", "skipped"} for score in scores),
        "mean_required_character_recall": round(
            sum(score["required_character_recall"] for score in with_required) / len(with_required)
            if with_required
            else 0.0,
            4,
        ),
        "no_evidence_control_clean_rate": round(
            sum(bool(score["no_evidence_control_clean"]) for score in no_evidence)
            / len(no_evidence)
            if no_evidence
            else 0.0,
            4,
        ),
        "exact_offset_rate": round(
            sum(bool(score["exact_offsets"]) for score in ok) / len(ok) if ok else 0.0,
            4,
        ),
    }


def _canonical_span(
    text: str,
    start: Any,
    end: Any,
    *,
    label: str,
    score: Any,
) -> dict[str, Any] | None:
    if not isinstance(start, int) or not isinstance(end, int):
        return None
    if start < 0 or end <= start or end > len(text):
        return None
    try:
        numeric_score = float(score)
    except (TypeError, ValueError):
        numeric_score = 0.0
    return {
        "text": text[start:end],
        "start": start,
        "end": end,
        "label": label,
        "score": round(max(0.0, min(1.0, numeric_score)), 6),
    }


def _finish_hitz_span(text: str, current: dict[str, Any]) -> dict[str, Any]:
    scores = current["scores"]
    return {
        "text": text[current["start"] : current["end"]],
        "start": current["start"],
        "end": current["end"],
        "label": "metaphor",
        "score": round(sum(scores) / len(scores), 6),
    }


def _deduplicate_spans(spans: list[dict[str, Any]]) -> list[dict[str, Any]]:
    best: dict[tuple[int, int, str], dict[str, Any]] = {}
    for span in spans:
        key = (span["start"], span["end"], span["label"])
        if key not in best or span["score"] > best[key]["score"]:
            best[key] = span
    return sorted(best.values(), key=lambda item: (item["start"], item["end"], item["label"]))


def _phrase_ranges(text: str, phrase: str) -> list[tuple[int, int]]:
    ranges = []
    start = 0
    while True:
        found = text.find(phrase, start)
        if found < 0:
            return ranges
        ranges.append((found, found + len(phrase)))
        start = found + max(1, len(phrase))


def _range_group_coverage(
    expected_ranges: list[tuple[int, int]], detected_ranges: list[tuple[int, int]]
) -> float:
    if not expected_ranges:
        return 0.0
    return max(_single_range_coverage(expected, detected_ranges) for expected in expected_ranges)


def _single_range_coverage(
    expected: tuple[int, int], detected_ranges: list[tuple[int, int]]
) -> float:
    expected_start, expected_end = expected
    covered = {
        index
        for detected_start, detected_end in detected_ranges
        for index in range(max(expected_start, detected_start), min(expected_end, detected_end))
    }
    return len(covered) / (expected_end - expected_start)
