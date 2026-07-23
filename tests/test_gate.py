from interogen.engine import InteroGenEngine
from interogen.gate import TransparentInputGate
from interogen.models import AnalysisRequest, GateAction


def test_gate_allows_direct_embodied_metaphor() -> None:
    decision = TransparentInputGate().evaluate(
        AnalysisRequest(text="胸口像压了一块石头，沉甸甸的。", language="zh")
    )

    assert decision.action == GateAction.ANALYZE
    assert decision.mapping_eligible is True


def test_gate_blocks_artifact_mapping_but_preserves_parser_evidence() -> None:
    result = InteroGenEngine().analyze(
        AnalysisRequest(text="The phone feels heavy.", language="en")
    )

    assert result.parser_output.evidence_spans
    assert result.parser_output.gate is not None
    assert result.parser_output.gate.action == GateAction.EVIDENCE_ONLY
    assert result.abstained is True
    assert result.candidates == []
    assert "input gate" in (result.abstain_reason or "")


def test_gate_abstains_for_non_embodied_language() -> None:
    decision = TransparentInputGate().evaluate(
        AnalysisRequest(text="I submitted the form yesterday.", language="en")
    )

    assert decision.action == GateAction.ABSTAIN
    assert decision.mapping_eligible is False


def test_gate_sends_mixed_quote_and_self_report_to_review() -> None:
    decision = TransparentInputGate().evaluate(
        AnalysisRequest(
            text="她说九点再来，我心里一沉。",
            language="zh",
        )
    )

    assert decision.action == GateAction.NEEDS_REVIEW
    assert decision.mapping_eligible is False


def test_gate_keeps_explicit_second_person_metaphor_out_of_mapper() -> None:
    decision = TransparentInputGate().evaluate(
        AnalysisRequest(text="它是一根抽打你灵魂的鞭子。", language="zh")
    )

    assert decision.action == GateAction.EVIDENCE_ONLY
    assert decision.mapping_eligible is False
