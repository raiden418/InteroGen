from __future__ import annotations

import json
from importlib.resources import files
from typing import Any

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from interogen.models import (
    AnalysisRequest,
    LLMParserPayload,
    MetaphorDomain,
    ParserOutput,
    PhysicalDimension,
)
from interogen.parsers.base import MetaphorParser, ParserError


class LLMParserSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    base_url: str = "http://127.0.0.1:18080/v1"
    model: str = "interogen-qwen3:4b-q4"
    api_key: str = "ollama"
    timeout_seconds: float = Field(default=120, gt=0, le=600)
    temperature: float = Field(default=0.1, ge=0, le=2)
    max_tokens: int = Field(default=1800, ge=128, le=8000)
    reasoning_effort: str | None = "none"
    trust_env: bool = False


class OpenAICompatibleMetaphorParser(MetaphorParser):
    prompt_version = "metaphor-parser-v0.3"

    def __init__(
        self,
        settings: LLMParserSettings | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.settings = settings or LLMParserSettings()
        self._transport = transport

    def parse(self, request: AnalysisRequest) -> ParserOutput:
        prompt = files("interogen.resources.prompts").joinpath("metaphor_parser_v0.3.md")
        payload: dict[str, Any] = {
            "model": self.settings.model,
            "messages": [
                {"role": "system", "content": prompt.read_text(encoding="utf-8")},
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "task": "extract_embodied_metaphor_evidence",
                            "text": request.text,
                            "language": request.language,
                            "context": request.context.model_dump() if request.context else None,
                            "output_schema": LLMParserPayload.model_json_schema(),
                        },
                        ensure_ascii=False,
                    ),
                },
            ],
            "temperature": self.settings.temperature,
            "max_tokens": self.settings.max_tokens,
            "response_format": {"type": "json_object"},
        }
        if self.settings.reasoning_effort is not None:
            payload["reasoning_effort"] = self.settings.reasoning_effort

        headers = {"Authorization": f"Bearer {self.settings.api_key}"}
        endpoint = f"{self.settings.base_url.rstrip('/')}/chat/completions"
        try:
            with httpx.Client(
                timeout=self.settings.timeout_seconds,
                transport=self._transport,
                trust_env=self.settings.trust_env,
            ) as client:
                response = client.post(endpoint, headers=headers, json=payload)
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ParserError(
                f"LLM parser request failed: {exc}",
                retryable=exc.response.status_code >= 500,
            ) from exc
        except httpx.RequestError as exc:
            raise ParserError(
                f"LLM parser request failed: {exc}",
                retryable=True,
            ) from exc

        content: str | None = None
        try:
            content = response.json()["choices"][0]["message"]["content"]
            raw_payload = json.loads(content)
            repaired_payload, vocabulary_warnings = self._repair_vocabulary(raw_payload)
            parsed = LLMParserPayload.model_validate(repaired_payload)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError, ValidationError) as exc:
            raise ParserError(
                f"LLM parser returned invalid structured output: {exc}",
                raw_output=content if content is not None else response.text,
            ) from exc

        try:
            repaired, offset_warnings = self._repair_offsets(parsed, request.text)
        except ParserError as exc:
            if exc.raw_output is None:
                exc.raw_output = content
            raise
        return ParserOutput(
            **repaired.model_dump(),
            backend="openai_compatible_llm",
            backend_version=self.settings.model,
            prompt_version=self.prompt_version,
            warnings=[
                "LLM output is a revisable evidence hypothesis and requires speaker confirmation.",
                *vocabulary_warnings,
                *offset_warnings,
            ],
        )

    @staticmethod
    def _repair_vocabulary(payload: Any) -> tuple[Any, list[str]]:
        if not isinstance(payload, dict):
            return payload, []
        warnings: list[str] = []
        domain_values = {item.value for item in MetaphorDomain}
        domain_aliases = {"energy": "intensity", "luminance": "light", "motion": "movement"}
        spans = payload.get("evidence_spans")
        if isinstance(spans, list):
            for span in spans:
                if not isinstance(span, dict) or not isinstance(
                    span.get("metaphor_domains"), list
                ):
                    continue
                repaired_domains: list[str] = []
                for raw_domain in span["metaphor_domains"]:
                    domain = domain_aliases.get(raw_domain, raw_domain)
                    if domain in domain_values:
                        repaired_domains.append(domain)
                    else:
                        warnings.append(f"Dropped unsupported metaphor domain: {raw_domain!r}.")
                span["metaphor_domains"] = list(dict.fromkeys(repaired_domains))

        dimension_values = {item.value for item in PhysicalDimension}
        dimension_aliases = {
            "intensity": "energy",
            "light": "luminance",
            "movement": "motion",
        }
        features = payload.get("physical_features")
        if isinstance(features, list):
            repaired_features: list[Any] = []
            for feature in features:
                if not isinstance(feature, dict):
                    repaired_features.append(feature)
                    continue
                raw_dimension = feature.get("dimension")
                dimension = dimension_aliases.get(raw_dimension, raw_dimension)
                if dimension not in dimension_values:
                    warnings.append(
                        f"Dropped physical feature with unsupported dimension: {raw_dimension!r}."
                    )
                    continue
                if dimension != raw_dimension:
                    warnings.append(
                        f"Normalised physical dimension {raw_dimension!r} to {dimension!r}."
                    )
                feature["dimension"] = dimension
                repaired_features.append(feature)
            payload["physical_features"] = repaired_features
        return payload, warnings

    @staticmethod
    def _repair_offsets(
        payload: LLMParserPayload, text: str
    ) -> tuple[LLMParserPayload, list[str]]:
        warnings: list[str] = []
        for span in payload.evidence_spans:
            offsets_match = (
                span.start is not None
                and span.end is not None
                and span.end <= len(text)
                and text[span.start : span.end] == span.text
            )
            if not offsets_match:
                first_match = text.find(span.text)
                if first_match >= 0:
                    span.start = first_match
                    span.end = first_match + len(span.text)
                else:
                    normalized_match = OpenAICompatibleMetaphorParser._find_normalized_span(
                        span.text, text
                    )
                    if normalized_match is None:
                        raise ParserError(f"Evidence text is not present in input: {span.text!r}")
                    first_match, end_match = normalized_match
                    original_evidence = span.text
                    span.text = text[first_match:end_match]
                    warnings.append(
                        "Restored evidence to an exact source slice after reversible punctuation "
                        f"normalisation: {original_evidence!r}."
                    )
                    span.start = first_match
                    span.end = end_match
            for cue in span.scope_cues:
                cue_offsets_match = (
                    cue.end <= len(text) and text[cue.start : cue.end] == cue.text
                )
                if cue_offsets_match:
                    continue
                occurrences = OpenAICompatibleMetaphorParser._find_all(text, cue.text)
                if not occurrences:
                    raise ParserError(f"Scope cue text is not present in input: {cue.text!r}")
                anchor = span.start if span.start is not None else 0
                cue.start = min(occurrences, key=lambda item: abs(item - anchor))
                cue.end = cue.start + len(cue.text)
                warnings.append(f"Repaired offsets for scope cue {cue.cue_id!r}.")
        return payload, warnings

    @staticmethod
    def _find_all(source: str, needle: str) -> list[int]:
        matches: list[int] = []
        search_from = 0
        while True:
            match = source.find(needle, search_from)
            if match < 0:
                return matches
            matches.append(match)
            search_from = match + max(1, len(needle))

    @staticmethod
    def _find_normalized_span(evidence: str, source: str) -> tuple[int, int] | None:
        ignored = frozenset("“”\u2018\u2019\"'。.!\uFF01?\uFF1F")

        def normalize(value: str) -> tuple[str, list[int]]:
            characters: list[str] = []
            offsets: list[int] = []
            for index, character in enumerate(value):
                if character in ignored:
                    continue
                characters.append(character.casefold())
                offsets.append(index)
            return "".join(characters), offsets

        normalized_evidence, _ = normalize(evidence)
        normalized_source, source_offsets = normalize(source)
        if not normalized_evidence:
            return None
        match = normalized_source.find(normalized_evidence)
        if match < 0 or normalized_source.find(normalized_evidence, match + 1) >= 0:
            return None
        start = source_offsets[match]
        end = source_offsets[match + len(normalized_evidence) - 1] + 1
        if evidence and evidence[0] in ignored:
            while start > 0 and source[start - 1] in ignored:
                start -= 1
        if evidence and evidence[-1] in ignored:
            while end < len(source) and source[end] in ignored:
                end += 1
        return start, end
