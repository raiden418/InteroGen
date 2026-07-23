from interogen.engine import InteroGenEngine
from interogen.models import AnalysisRequest


def test_engine_returns_revisable_candidate() -> None:
    engine = InteroGenEngine()
    request = AnalysisRequest(text="The space feels cold, heavy, and tight.", language="en")

    first = engine.analyze(request)
    second = engine.analyze(request)

    assert first.analysis_id == second.analysis_id
    assert not first.abstained
    assert first.parser_output.gate is not None
    assert first.parser_output.gate.mapping_eligible is True
    assert first.candidates[0].requires_speaker_confirmation
    assert first.candidates[0].pleasantness.lower <= first.candidates[0].pleasantness.mean
    assert "true state" in first.notices[0]


def test_engine_abstains_without_evidence() -> None:
    result = InteroGenEngine().analyze(
        AnalysisRequest(text="I submitted the form yesterday.", language="en")
    )

    assert result.abstained
    assert not result.candidates


def test_engine_maps_only_asserted_evidence_after_scope_filtering() -> None:
    result = InteroGenEngine().analyze(
        AnalysisRequest(
            text="My chest is not heavy anymore; it feels open and light.",
            language="en",
        )
    )
    spans = {span.text: span for span in result.parser_output.evidence_spans}

    assert not result.abstained
    assert spans["heavy"].span_id not in result.candidates[0].evidence_span_ids
    assert result.candidates[0].method == "transparent-candidate-linear-v0.3"
