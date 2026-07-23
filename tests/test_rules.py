from interogen.mapper import TransparentCandidateMapper
from interogen.models import AnalysisRequest, AssertionStatus
from interogen.parsers.rules import RuleMetaphorParser


def test_english_rules_extract_exact_evidence() -> None:
    text = "My chest feels packed with wet cotton."
    output = RuleMetaphorParser().parse(AnalysisRequest(text=text, language="en"))

    assert not output.abstained
    assert {span.text for span in output.evidence_spans} == {"packed", "wet cotton"}
    assert all(text[span.start : span.end] == span.text for span in output.evidence_spans)
    assert {feature.dimension.value for feature in output.physical_features} >= {
        "constraint",
        "density",
        "texture",
        "weight",
    }


def test_chinese_rules_extract_multiple_images() -> None:
    output = RuleMetaphorParser().parse(
        AnalysisRequest(text="胸口像塞了一团湿棉花，沉甸甸的。", language="zh")
    )

    assert not output.abstained
    assert {span.text for span in output.evidence_spans} == {"湿棉花", "沉甸甸"}


def test_rule_parser_abstains_for_unsupported_language() -> None:
    output = RuleMetaphorParser().parse(AnalysisRequest(text="Un texte ambigu", language="fr"))

    assert output.abstained
    assert output.uncertainty == 1
    assert not output.physical_features


def test_english_rules_preserve_negated_evidence_but_exclude_it_from_mapping() -> None:
    text = "My chest is not heavy anymore; it feels open and light."
    output = RuleMetaphorParser().parse(AnalysisRequest(text=text, language="en"))
    spans = {span.text: span for span in output.evidence_spans}

    assert spans["heavy"].assertion_status == AssertionStatus.NEGATED
    assert [(cue.text, cue.cue_type.value) for cue in spans["heavy"].scope_cues] == [
        ("not", "negation"),
        ("anymore", "temporal"),
    ]
    assert spans["open"].assertion_status == AssertionStatus.ASSERTED
    candidate = TransparentCandidateMapper().map(output)[0]
    assert spans["heavy"].span_id not in candidate.evidence_span_ids
    assert {spans["open"].span_id, spans["light"].span_id} <= set(
        candidate.evidence_span_ids
    )


def test_chinese_rules_do_not_leak_negation_across_clause_boundary() -> None:
    text = "胸口已经不堵了，现在是松开的。"
    output = RuleMetaphorParser().parse(AnalysisRequest(text=text, language="zh"))
    spans = {span.text: span for span in output.evidence_spans}

    assert spans["堵"].assertion_status == AssertionStatus.NEGATED
    assert spans["堵"].scope_cues[0].text == "不"
    assert spans["松开"].assertion_status == AssertionStatus.ASSERTED


def test_mapper_rejects_feature_with_mixed_assertion_support() -> None:
    text = "My chest is not heavy anymore; it feels open and light."
    output = RuleMetaphorParser().parse(AnalysisRequest(text=text, language="en"))
    spans = {span.text: span for span in output.evidence_spans}
    mixed_feature = output.physical_features[1].model_copy(
        update={"evidence_span_ids": [spans["heavy"].span_id, spans["open"].span_id]}
    )
    mixed_output = output.model_copy(update={"physical_features": [mixed_feature]})

    assert TransparentCandidateMapper().map(mixed_output) == []
