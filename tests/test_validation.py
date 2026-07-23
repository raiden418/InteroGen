import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from interogen.engine import InteroGenEngine
from interogen.models import AnalysisRequest, LanguageEvidenceFeedback, LLMParserPayload
from interogen.validation import validate_against_schema, validate_record

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize("name", ["en-synthetic.json", "zh-synthetic.json"])
def test_examples_match_runtime_and_json_schema(name: str) -> None:
    record = json.loads((ROOT / "schemas" / "examples" / name).read_text(encoding="utf-8"))

    validate_record(record)
    assert not validate_against_schema(
        record, ROOT / "schemas" / "interogen-record-v0.1.schema.json"
    )


def test_runtime_validation_rejects_misaligned_span() -> None:
    record = json.loads(
        (ROOT / "schemas" / "examples" / "en-synthetic.json").read_text(encoding="utf-8")
    )
    record["evidence_spans"][0]["start"] = 0

    with pytest.raises(ValidationError):
        validate_record(record)


def test_parser_output_matches_static_schema() -> None:
    schema = json.loads(
        (ROOT / "schemas" / "parser-output-v0.4.schema.json").read_text(encoding="utf-8")
    )
    output = InteroGenEngine().analyze(
        AnalysisRequest(text="My chest feels heavy.", language="en")
    ).parser_output

    Draft202012Validator(schema).validate(output.model_dump(mode="json"))


def test_llm_output_schema_requires_scope_fields() -> None:
    schema = LLMParserPayload.model_json_schema()

    assert {"assertion_status", "scope_cues"} <= set(
        schema["$defs"]["LLMEvidenceSpan"]["required"]
    )
    assert "parser_confidence" in schema["$defs"]["LLMEvidenceSpan"]["required"]
    assert "annotator_confidence" not in schema["$defs"]["LLMEvidenceSpan"]["properties"]


def test_uncertain_self_report_matches_v02_runtime_and_schema() -> None:
    record = json.loads(
        (ROOT / "schemas" / "examples" / "zh-uncertain-self-report-v0.2.json").read_text(
            encoding="utf-8"
        )
    )

    validate_record(record)
    assert not validate_against_schema(
        record, ROOT / "schemas" / "interogen-record-v0.2.schema.json"
    )


def test_v01_record_rejects_v02_self_report_fields() -> None:
    record = json.loads(
        (ROOT / "schemas" / "examples" / "en-synthetic.json").read_text(encoding="utf-8")
    )
    record["self_report"]["expression_fit"] = 0.5

    with pytest.raises(ValidationError, match=r"schema_version 0\.2"):
        validate_record(record)


def test_feedback_runtime_matches_v02_schema() -> None:
    feedback = LanguageEvidenceFeedback.model_validate(
        {
            "respondent_role": "author_retrospective",
            "evidence_judgment": "partial",
            "self_report": {
                "pleasantness": -0.4,
                "activation": 0.1,
                "report_basis": "distant_retrospective",
                "dimension_confidence": 0.35,
                "expression_fit": 0.55,
                "uncertainty_note": "只能记得大致方向。",
            },
        }
    )
    schema = json.loads(
        (ROOT / "schemas" / "language-evidence-feedback-v0.2.schema.json").read_text(
            encoding="utf-8"
        )
    )

    Draft202012Validator(schema).validate(feedback.model_dump(mode="json"))

    invalid_feedback = feedback.model_dump(mode="json")
    invalid_feedback["respondent_role"] = "independent_reviewer"
    assert list(Draft202012Validator(schema).iter_errors(invalid_feedback))


@pytest.mark.parametrize("respondent_role", ["independent_reviewer", "unclear"])
def test_feedback_rejects_self_report_from_non_speaker_role(respondent_role: str) -> None:
    with pytest.raises(ValidationError, match="original-speaker role"):
        LanguageEvidenceFeedback.model_validate(
            {
                "respondent_role": respondent_role,
                "self_report": {"pleasantness": 0.1, "activation": -0.2},
            }
        )


def test_context_requires_explicit_source_provenance() -> None:
    with pytest.raises(ValidationError, match="speaker_supplied"):
        AnalysisRequest.model_validate({"text": "My chest feels heavy.", "context": {}})


def test_negation_scope_matches_v03_runtime_and_schema() -> None:
    record = json.loads(
        (ROOT / "schemas" / "examples" / "zh-negation-scope-v0.3.json").read_text(
            encoding="utf-8"
        )
    )

    validate_record(record)
    assert not validate_against_schema(
        record, ROOT / "schemas" / "interogen-record-v0.3.schema.json"
    )


def test_v04_self_report_has_explicit_speaker_provenance() -> None:
    record = json.loads(
        (ROOT / "schemas" / "examples" / "zh-speaker-self-report-v0.4.json").read_text(
            encoding="utf-8"
        )
    )
    schema_path = ROOT / "schemas" / "interogen-record-v0.4.schema.json"

    validate_record(record)
    assert not validate_against_schema(record, schema_path)

    record.pop("self_report_provenance")
    with pytest.raises(ValidationError, match="self_report_provenance"):
        validate_record(record)
    assert validate_against_schema(record, schema_path)


def test_language_lab_keeps_review_and_speaker_corrections_separate() -> None:
    html = (
        ROOT / "src" / "interogen" / "resources" / "language_evidence_lab.html"
    ).read_text(encoding="utf-8")

    assert 'id="correction"' in html
    assert 'id="speaker-correction"' in html
    assert 'interpretation_correction:byId("correction")' in html
    assert 'speaker_correction:byId("speaker-correction")' in html
    assert 'speaker_correction:byId("correction")' not in html
    assert "standard_implementation_status:standard?.implementation_status" in html
    assert "capability_layer:standard?.capability_layer" in html


def test_v02_record_rejects_v03_scope_fields() -> None:
    record = json.loads(
        (ROOT / "schemas" / "examples" / "zh-negation-scope-v0.3.json").read_text(
            encoding="utf-8"
        )
    )
    record["schema_version"] = "0.2"

    with pytest.raises(ValidationError, match=r"schema_version 0\.3"):
        validate_record(record)


def test_negated_evidence_requires_negation_cue() -> None:
    record = json.loads(
        (ROOT / "schemas" / "examples" / "zh-negation-scope-v0.3.json").read_text(
            encoding="utf-8"
        )
    )
    record["evidence_spans"][0]["scope_cues"] = []

    with pytest.raises(ValidationError, match="requires a negation cue"):
        validate_record(record)
