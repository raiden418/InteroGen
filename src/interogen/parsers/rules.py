from __future__ import annotations

import re
from importlib.resources import files
from statistics import fmean
from typing import Any

import yaml

from interogen.models import (
    AnalysisRequest,
    AssertionStatus,
    MetaphorDomain,
    ParserEvidenceSpan,
    ParserOutput,
    PhysicalDimension,
    PhysicalFeature,
    ScopeCue,
    ScopeCueType,
)
from interogen.parsers.base import MetaphorParser


class RuleMetaphorParser(MetaphorParser):
    backend_version = "rules-v0.2"

    def __init__(self, rules: dict[str, Any] | None = None) -> None:
        self._rules_override = rules

    def parse(self, request: AnalysisRequest) -> ParserOutput:
        language = request.language.split("-", maxsplit=1)[0].lower()
        rules = self._rules_override or self._load_rules(language)
        if not rules:
            return ParserOutput(
                uncertainty=1.0,
                abstained=True,
                abstain_reason=(
                    f"No reviewed deterministic rules are available for language '{language}'."
                ),
                backend="deterministic_rules",
                backend_version=self.backend_version,
                warnings=[
                    "Unsupported languages are not mapped through another language by default."
                ],
            )

        spans: list[ParserEvidenceSpan] = []
        features: list[PhysicalFeature] = []
        occupied: list[tuple[int, int]] = []
        normalized_text = request.text.casefold()
        sorted_rules = sorted(
            rules.get("rules", []),
            key=lambda item: len(item["phrase"]),
            reverse=True,
        )

        for rule in sorted_rules:
            phrase = str(rule["phrase"])
            normalized_phrase = phrase.casefold()
            search_from = 0
            while True:
                start = normalized_text.find(normalized_phrase, search_from)
                if start < 0:
                    break
                end = start + len(phrase)
                search_from = end
                if any(start < used_end and end > used_start for used_start, used_end in occupied):
                    continue
                occupied.append((start, end))
                span_id = f"span-{len(spans) + 1:03d}"
                confidence = float(rule.get("confidence", 0.7))
                assertion_status, scope_cues = self._scope_for_match(
                    request.text, start, end, language, span_id
                )
                spans.append(
                    ParserEvidenceSpan(
                        span_id=span_id,
                        text=request.text[start:end],
                        start=start,
                        end=end,
                        body_reference=rule.get("body_reference"),
                        metaphor_domains=[MetaphorDomain(value) for value in rule["domains"]],
                        literal_gloss=rule.get("literal_gloss"),
                        parser_confidence=confidence,
                        assertion_status=assertion_status,
                        scope_cues=scope_cues,
                    )
                )
                for feature_data in rule.get("features", []):
                    features.append(
                        PhysicalFeature(
                            feature_id=f"feature-{len(features) + 1:03d}",
                            dimension=PhysicalDimension(feature_data["dimension"]),
                            value=float(feature_data["value"]),
                            salience=float(feature_data.get("salience", 0.7)),
                            confidence=confidence,
                            evidence_span_ids=[span_id],
                            interpretation_note=feature_data.get("note"),
                        )
                    )

        if not features:
            return ParserOutput(
                uncertainty=1.0,
                abstained=True,
                abstain_reason="No documented embodied-metaphor evidence was found.",
                backend="deterministic_rules",
                backend_version=self.backend_version,
                warnings=["No result is preferable to guessing from unsupported wording."],
            )

        confidence = fmean(feature.confidence for feature in features)
        coverage_factor = min(1.0, len(spans) / 3)
        uncertainty = max(0.05, min(1.0, 1 - confidence * (0.65 + 0.35 * coverage_factor)))
        return ParserOutput(
            evidence_spans=sorted(spans, key=lambda span: span.start or 0),
            physical_features=features,
            uncertainty=round(uncertainty, 4),
            abstained=False,
            backend="deterministic_rules",
            backend_version=self.backend_version,
            warnings=[
                "Rule mappings are engineering seeds for testing, not universal cultural meanings."
            ],
        )

    @staticmethod
    def _load_rules(language: str) -> dict[str, Any] | None:
        resource = files("interogen.resources.rules").joinpath(f"{language}.yaml")
        if not resource.is_file():
            return None
        return yaml.safe_load(resource.read_text(encoding="utf-8"))

    @staticmethod
    def _scope_for_match(
        text: str,
        start: int,
        end: int,
        language: str,
        span_id: str,
    ) -> tuple[AssertionStatus, list[ScopeCue]]:
        cues: list[ScopeCue] = []
        if language == "en":
            prefix_start = max(0, start - 24)
            prefix = text[prefix_start:start]
            matches = list(
                re.finditer(
                    r"\b(?:not|never|no|without)\b|(?:is|was|are|were|do|did)n't",
                    prefix,
                    re.I,
                )
            )
            if matches:
                match = matches[-1]
                cue_start = prefix_start + match.start()
                cues.append(
                    ScopeCue(
                        cue_id=f"{span_id}-cue-001",
                        cue_type=ScopeCueType.NEGATION,
                        text=text[cue_start : prefix_start + match.end()],
                        start=cue_start,
                        end=prefix_start + match.end(),
                    )
                )
                suffix = text[end : min(len(text), end + 16)]
                temporal_match = re.search(r"\b(?:anymore|now)\b", suffix, re.I)
                if temporal_match:
                    cue_start = end + temporal_match.start()
                    cues.append(
                        ScopeCue(
                            cue_id=f"{span_id}-cue-002",
                            cue_type=ScopeCueType.TEMPORAL,
                            text=text[cue_start : end + temporal_match.end()],
                            start=cue_start,
                            end=end + temporal_match.end(),
                        )
                    )
                return AssertionStatus.NEGATED, cues
        elif language == "zh":
            prefix_start = max(0, start - 8)
            prefix = text[prefix_start:start]
            matches = list(re.finditer(r"并非|不是|没有|没|未|不", prefix))
            if matches:
                match = matches[-1]
                intervening = prefix[match.end() :]
                if re.search(r"[，。\uFF1B\uFF01\uFF1F,.!?;]", intervening):
                    return AssertionStatus.ASSERTED, cues
                cue_start = prefix_start + match.start()
                cues.append(
                    ScopeCue(
                        cue_id=f"{span_id}-cue-001",
                        cue_type=ScopeCueType.NEGATION,
                        text=text[cue_start : prefix_start + match.end()],
                        start=cue_start,
                        end=prefix_start + match.end(),
                    )
                )
                return AssertionStatus.NEGATED, cues
        return AssertionStatus.ASSERTED, cues
