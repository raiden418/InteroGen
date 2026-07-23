from __future__ import annotations

from importlib.resources import files
from math import sqrt
from typing import Any

import yaml

from interogen.models import (
    AssertionStatus,
    CandidateHypothesis,
    DimensionEstimate,
    ParserOutput,
    PhysicalFeature,
)


class TransparentCandidateMapper:
    version = "transparent-candidate-linear-v0.3"

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        if config is None:
            resource = files("interogen.resources").joinpath("mapping_v0.1.yaml")
            config = yaml.safe_load(resource.read_text(encoding="utf-8"))
        self.config = config

    def map(self, parser_output: ParserOutput) -> list[CandidateHypothesis]:
        active_features = self.active_features(parser_output)
        if (
            parser_output.abstained
            or not active_features
            or (parser_output.gate is not None and not parser_output.gate.mapping_eligible)
        ):
            return []

        pleasantness = self._score(active_features, self.config["pleasantness"])
        activation = self._score(active_features, self.config["activation"])
        mean_confidence = sum(
            feature.confidence * feature.salience for feature in active_features
        ) / sum(feature.salience for feature in active_features)
        asserted_span_ids = {
            span.span_id
            for span in parser_output.evidence_spans
            if span.assertion_status == AssertionStatus.ASSERTED
        }
        supporting_span_ids = sorted(
            {
                span_id
                for feature in active_features
                for span_id in feature.evidence_span_ids
                if span_id in asserted_span_ids
            }
        )
        evidence_factor = min(1.0, sqrt(len(supporting_span_ids)) / sqrt(3))
        confidence = mean_confidence * evidence_factor * (1 - 0.55 * parser_output.uncertainty)
        confidence = round(max(0.0, min(0.95, confidence)), 4)
        if confidence < float(self.config["minimum_confidence"]):
            return []

        margin = max(0.18, min(0.85, 0.92 - confidence))
        return [
            CandidateHypothesis(
                hypothesis_id="candidate-001",
                pleasantness=self._estimate(pleasantness, margin),
                activation=self._estimate(activation, margin),
                confidence=confidence,
                method=self.version,
                evidence_span_ids=supporting_span_ids,
            )
        ]

    @staticmethod
    def active_features(parser_output: ParserOutput) -> list[PhysicalFeature]:
        asserted_span_ids = {
            span.span_id
            for span in parser_output.evidence_spans
            if span.assertion_status == AssertionStatus.ASSERTED
        }
        return [
            feature
            for feature in parser_output.physical_features
            if set(feature.evidence_span_ids) <= asserted_span_ids
        ]

    @staticmethod
    def _score(features: list[PhysicalFeature], weights: dict[str, float]) -> float:
        numerator = 0.0
        denominator = 0.0
        for feature in features:
            weight = float(weights.get(feature.dimension.value, 0))
            contribution_weight = abs(weight) * feature.salience * feature.confidence
            numerator += weight * feature.value * feature.salience * feature.confidence
            denominator += contribution_weight
        if denominator == 0:
            return 0.0
        return max(-1.0, min(1.0, numerator / denominator))

    @staticmethod
    def _estimate(mean: float, margin: float) -> DimensionEstimate:
        return DimensionEstimate(
            mean=round(mean, 4),
            lower=round(max(-1.0, mean - margin), 4),
            upper=round(min(1.0, mean + margin), 4),
        )
