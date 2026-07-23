from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class MetaphorDomain(StrEnum):
    BODY = "body"
    CONSTRAINT = "constraint"
    DENSITY = "density"
    INTENSITY = "intensity"
    LIGHT = "light"
    MATERIAL = "material"
    MOVEMENT = "movement"
    PRESSURE = "pressure"
    SPACE = "space"
    TEMPERATURE = "temperature"
    TEXTURE = "texture"
    WEIGHT = "weight"


class PhysicalDimension(StrEnum):
    CONSTRAINT = "constraint"
    DENSITY = "density"
    ENERGY = "energy"
    LUMINANCE = "luminance"
    MOTION = "motion"
    PRESSURE = "pressure"
    TEMPERATURE = "temperature"
    TEXTURE = "texture"
    WEIGHT = "weight"


class GateAction(StrEnum):
    ANALYZE = "analyze"
    EVIDENCE_ONLY = "evidence_only"
    ABSTAIN = "abstain"
    NEEDS_REVIEW = "needs_review"


class InputAttribution(StrEnum):
    SELF = "self"
    ATTRIBUTED_OR_QUOTED = "attributed_or_quoted"
    MIXED = "mixed"
    UNCLEAR = "unclear"


class LanguageMode(StrEnum):
    EMBODIED_METAPHOR = "embodied_metaphor"
    LITERAL_PHYSICAL = "literal_physical"
    CONVENTIONAL_METAPHOR = "conventional_metaphor"
    NON_EMBODIED = "non_embodied"
    UNCLEAR = "unclear"


class DescriptionTarget(StrEnum):
    SELF = "self"
    OTHER_PERSON = "other_person"
    ARTIFACT_OR_SYSTEM = "artifact_or_system"
    FICTIONAL_OR_QUOTED = "fictional_or_quoted"
    GENERAL = "general"
    UNCLEAR = "unclear"


class ReportBasis(StrEnum):
    CONCURRENT = "concurrent"
    RECENT_RETROSPECTIVE = "recent_retrospective"
    DISTANT_RETROSPECTIVE = "distant_retrospective"
    HYPOTHETICAL = "hypothetical"
    UNCLEAR = "unclear"


class RespondentRole(StrEnum):
    ORIGINAL_SPEAKER = "original_speaker"
    AUTHOR_RETROSPECTIVE = "author_retrospective"
    INDEPENDENT_REVIEWER = "independent_reviewer"
    UNCLEAR = "unclear"


class AssertionStatus(StrEnum):
    ASSERTED = "asserted"
    NEGATED = "negated"
    UNCERTAIN = "uncertain"
    HYPOTHETICAL = "hypothetical"
    UNCLEAR = "unclear"


class ScopeCueType(StrEnum):
    NEGATION = "negation"
    UNCERTAINTY = "uncertainty"
    HYPOTHETICAL = "hypothetical"
    TEMPORAL = "temporal"


class AnalysisContext(StrictModel):
    speaker_supplied: bool
    language_variety: str | None = Field(default=None, max_length=64)
    coarse_time_of_day: Literal["morning", "afternoon", "evening", "night"] | None = None
    activity: str | None = Field(default=None, max_length=160)
    setting: str | None = Field(default=None, max_length=160)
    note: str | None = Field(default=None, max_length=1000)


class ScopeCue(StrictModel):
    cue_id: str = Field(min_length=1, max_length=80)
    cue_type: ScopeCueType
    text: str = Field(min_length=1, max_length=200)
    start: int = Field(ge=0)
    end: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_offsets(self) -> ScopeCue:
        if self.end <= self.start:
            raise ValueError("end must be greater than start")
        return self


class EvidenceSpanBase(StrictModel):
    span_id: str = Field(min_length=1, max_length=80)
    text: str = Field(min_length=1, max_length=1000)
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, ge=0)
    body_reference: str | None = Field(default=None, max_length=120)
    metaphor_domains: list[MetaphorDomain] = Field(default_factory=list)
    literal_gloss: str | None = Field(default=None, max_length=500)
    assertion_status: AssertionStatus = AssertionStatus.ASSERTED
    scope_cues: list[ScopeCue] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_offsets(self) -> EvidenceSpanBase:
        if (self.start is None) != (self.end is None):
            raise ValueError("start and end must both be present or both be absent")
        if self.start is not None and self.end is not None and self.end <= self.start:
            raise ValueError("end must be greater than start")
        required_cue = {
            AssertionStatus.NEGATED: ScopeCueType.NEGATION,
            AssertionStatus.UNCERTAIN: ScopeCueType.UNCERTAINTY,
            AssertionStatus.HYPOTHETICAL: ScopeCueType.HYPOTHETICAL,
        }.get(self.assertion_status)
        if required_cue is not None and not any(
            cue.cue_type == required_cue for cue in self.scope_cues
        ):
            raise ValueError(
                f"{self.assertion_status.value} evidence requires a {required_cue.value} cue"
            )
        return self


class EvidenceSpan(EvidenceSpanBase):
    """Human-annotated evidence stored in a provenance-bearing research record."""

    annotator_confidence: float = Field(ge=0, le=1)


class ParserEvidenceSpan(EvidenceSpanBase):
    """Machine-proposed evidence emitted by a parser backend."""

    parser_confidence: float = Field(ge=0, le=1)


class PhysicalFeature(StrictModel):
    feature_id: str = Field(min_length=1, max_length=80)
    dimension: PhysicalDimension
    value: float = Field(ge=-1, le=1)
    salience: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    evidence_span_ids: list[str] = Field(min_length=1)
    interpretation_note: str | None = Field(default=None, max_length=500)


class SelfReport(StrictModel):
    pleasantness: float | None = Field(default=None, ge=-1, le=1)
    activation: float | None = Field(default=None, ge=-1, le=1)
    report_basis: ReportBasis | None = None
    dimension_confidence: float | None = Field(default=None, ge=0, le=1)
    expression_fit: float | None = Field(default=None, ge=0, le=1)
    speaker_correction: str | None = Field(default=None, max_length=2000)
    uncertainty_note: str | None = Field(default=None, max_length=1000)


class LanguageEvidenceFeedback(StrictModel):
    respondent_role: RespondentRole = RespondentRole.UNCLEAR
    evidence_judgment: Literal["correct", "partial", "incorrect", "uncertain"] | None = None
    abstention_appropriate: Literal["yes", "no", "na"] | None = None
    interpretation_overreach: Literal["no", "yes", "uncertain"] | None = None
    interpretation_correction: str | None = Field(default=None, max_length=2000)
    self_report: SelfReport | None = None
    observation_note: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def validate_self_report_role(self) -> LanguageEvidenceFeedback:
        speaker_roles = {
            RespondentRole.ORIGINAL_SPEAKER,
            RespondentRole.AUTHOR_RETROSPECTIVE,
        }
        if self.self_report is not None and self.respondent_role not in speaker_roles:
            raise ValueError("self_report requires an original-speaker role")
        return self


class InputGateDecision(StrictModel):
    action: GateAction
    attribution: InputAttribution
    language_mode: LanguageMode
    target: DescriptionTarget
    context_sufficient: bool
    mapping_eligible: bool
    confidence: float = Field(ge=0, le=1)
    reasons: list[str] = Field(default_factory=list, max_length=8)
    gate_version: str = Field(min_length=1, max_length=120)

    @model_validator(mode="after")
    def validate_mapping_action(self) -> InputGateDecision:
        if self.mapping_eligible != (self.action == GateAction.ANALYZE):
            raise ValueError("mapping_eligible must be true exactly when action is analyze")
        return self


class Provenance(StrictModel):
    collection_protocol: str = Field(min_length=1, max_length=120)
    license: str = Field(min_length=1, max_length=120)
    review_status: Literal["draft", "reviewed", "approved", "withdrawn"]
    source_uri: str | None = Field(default=None, max_length=1000)


class SelfReportProvenance(StrictModel):
    respondent_role: Literal["original_speaker", "author_retrospective"]


class InteroGenRecord(StrictModel):
    schema_version: Literal["0.1", "0.2", "0.3", "0.4"] = "0.4"
    record_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{2,79}$")
    text: str = Field(min_length=1, max_length=5000)
    language: str = Field(pattern=r"^[a-z]{2,3}$")
    language_variety: str | None = Field(default=None, max_length=64)
    source_type: Literal["synthetic_example", "public_domain", "consented_submission"]
    consent_tier: Literal["public_example", "research_only", "restricted", "withdrawn"]
    context: AnalysisContext | None = None
    evidence_spans: list[EvidenceSpan] = Field(default_factory=list)
    self_report: SelfReport | None = None
    self_report_provenance: SelfReportProvenance | None = None
    provenance: Provenance

    @model_validator(mode="after")
    def validate_span_text(self) -> InteroGenRecord:
        for span in self.evidence_spans:
            if (
                span.start is not None
                and span.end is not None
                and (span.end > len(self.text) or self.text[span.start : span.end] != span.text)
            ):
                raise ValueError(f"span {span.span_id} does not match record text")
            for cue in span.scope_cues:
                if cue.end > len(self.text) or self.text[cue.start : cue.end] != cue.text:
                    raise ValueError(
                        f"scope cue {cue.cue_id} for span {span.span_id} "
                        "does not match record text"
                    )
        if self.schema_version == "0.1" and self.self_report is not None:
            v02_fields = {
                "report_basis",
                "dimension_confidence",
                "expression_fit",
                "uncertainty_note",
            }
            if self.self_report.model_fields_set & v02_fields:
                raise ValueError("self-report uncertainty fields require schema_version 0.2")
        if self.schema_version in {"0.1", "0.2"}:
            v03_fields = {"assertion_status", "scope_cues"}
            if any(span.model_fields_set & v03_fields for span in self.evidence_spans):
                raise ValueError("evidence scope fields require schema_version 0.3")
        if self.schema_version == "0.4":
            required_fields = {"self_report", "self_report_provenance"}
            if not required_fields <= self.model_fields_set:
                raise ValueError(
                    "schema_version 0.4 requires explicit self_report and "
                    "self_report_provenance fields"
                )
            if (self.self_report is None) != (self.self_report_provenance is None):
                raise ValueError(
                    "self_report_provenance must be present exactly when self_report is present"
                )
        elif self.self_report_provenance is not None:
            raise ValueError("self_report_provenance requires schema_version 0.4")
        return self


class ParserOutput(StrictModel):
    evidence_spans: list[ParserEvidenceSpan] = Field(default_factory=list)
    physical_features: list[PhysicalFeature] = Field(default_factory=list)
    alternative_readings: list[str] = Field(default_factory=list, max_length=5)
    alternative_needed: bool | None = None
    gate: InputGateDecision | None = None
    uncertainty: float = Field(ge=0, le=1)
    abstained: bool
    abstain_reason: str | None = Field(default=None, max_length=500)
    backend: str = Field(min_length=1, max_length=120)
    backend_version: str = Field(min_length=1, max_length=120)
    prompt_version: str | None = Field(default=None, max_length=120)
    warnings: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_evidence_links(self) -> ParserOutput:
        span_ids = {span.span_id for span in self.evidence_spans}
        for feature in self.physical_features:
            missing = set(feature.evidence_span_ids) - span_ids
            if missing:
                message = f"feature {feature.feature_id} references missing spans: {missing}"
                raise ValueError(message)
        if self.abstained and self.physical_features:
            raise ValueError("abstained parser output cannot contain physical features")
        return self


class DimensionEstimate(StrictModel):
    mean: float = Field(ge=-1, le=1)
    lower: float = Field(ge=-1, le=1)
    upper: float = Field(ge=-1, le=1)

    @model_validator(mode="after")
    def validate_interval(self) -> DimensionEstimate:
        if not self.lower <= self.mean <= self.upper:
            raise ValueError("estimate must be inside its interval")
        return self


class CandidateHypothesis(StrictModel):
    hypothesis_id: str
    pleasantness: DimensionEstimate
    activation: DimensionEstimate
    confidence: float = Field(ge=0, le=1)
    method: str
    evidence_span_ids: list[str]
    requires_speaker_confirmation: bool = True


class AnalysisRequest(StrictModel):
    text: str = Field(min_length=1, max_length=5000)
    language: str = Field(default="en", pattern=r"^[a-z]{2,3}$")
    context: AnalysisContext | None = None


class AnalysisResult(StrictModel):
    analysis_id: str
    request: AnalysisRequest
    parser_output: ParserOutput
    candidates: list[CandidateHypothesis] = Field(default_factory=list)
    abstained: bool
    abstain_reason: str | None = None
    notices: list[str]
    engine_version: str


class LLMEvidenceSpan(ParserEvidenceSpan):
    assertion_status: AssertionStatus
    scope_cues: list[ScopeCue]


class LLMParserPayload(StrictModel):
    evidence_spans: list[LLMEvidenceSpan] = Field(default_factory=list)
    physical_features: list[PhysicalFeature] = Field(default_factory=list)
    alternative_readings: list[str] = Field(default_factory=list, max_length=5)
    uncertainty: float = Field(ge=0, le=1)
    abstained: bool
    abstain_reason: str | None = Field(default=None, max_length=500)
