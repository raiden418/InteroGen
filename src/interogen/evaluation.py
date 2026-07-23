from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class SpanMetrics:
    precision: float
    recall: float
    f1: float


@dataclass(frozen=True)
class CoveragePoint:
    threshold: float
    coverage: float
    risk: float


def span_f1(
    predicted: Iterable[tuple[int, int]], expected: Iterable[tuple[int, int]]
) -> SpanMetrics:
    predicted_chars = _covered_characters(predicted)
    expected_chars = _covered_characters(expected)
    overlap = len(predicted_chars & expected_chars)
    precision = overlap / len(predicted_chars) if predicted_chars else float(not expected_chars)
    recall = overlap / len(expected_chars) if expected_chars else float(not predicted_chars)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return SpanMetrics(precision=precision, recall=recall, f1=f1)


def expected_calibration_error(
    probabilities: Sequence[float], outcomes: Sequence[bool], bins: int = 10
) -> float:
    if len(probabilities) != len(outcomes):
        raise ValueError("probabilities and outcomes must have equal length")
    if not probabilities:
        return 0.0
    if bins < 1:
        raise ValueError("bins must be positive")
    error = 0.0
    for bin_index in range(bins):
        lower = bin_index / bins
        upper = (bin_index + 1) / bins
        members = [
            index
            for index, probability in enumerate(probabilities)
            if lower <= probability < upper or (bin_index == bins - 1 and probability == 1)
        ]
        if not members:
            continue
        confidence = sum(probabilities[index] for index in members) / len(members)
        accuracy = sum(outcomes[index] for index in members) / len(members)
        error += len(members) / len(probabilities) * abs(accuracy - confidence)
    return error


def selective_risk_curve(
    confidences: Sequence[float], errors: Sequence[float], thresholds: Sequence[float]
) -> list[CoveragePoint]:
    if len(confidences) != len(errors):
        raise ValueError("confidences and errors must have equal length")
    points: list[CoveragePoint] = []
    for threshold in thresholds:
        selected = [
            error
            for confidence, error in zip(confidences, errors, strict=True)
            if confidence >= threshold
        ]
        coverage = len(selected) / len(errors) if errors else 0.0
        risk = sum(selected) / len(selected) if selected else 0.0
        points.append(CoveragePoint(threshold=threshold, coverage=coverage, risk=risk))
    return points


def _covered_characters(spans: Iterable[tuple[int, int]]) -> set[int]:
    covered: set[int] = set()
    for start, end in spans:
        if start < 0 or end <= start:
            raise ValueError("spans must use non-negative, end-exclusive offsets")
        covered.update(range(start, end))
    return covered
