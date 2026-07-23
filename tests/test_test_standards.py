import json
from importlib.resources import files

from interogen.models import AnalysisRequest


def test_language_evidence_standards_have_research_contracts() -> None:
    resource = files("interogen.resources").joinpath("test_standards_v0.2.json")
    payload = json.loads(resource.read_text(encoding="utf-8"))
    identifiers = set()
    statuses = set()
    modes = set()
    status_identifiers: dict[str, set[str]] = {"current": set(), "target": set()}
    required_source_fields = {
        "origin_type",
        "source_role",
        "authorized_purpose",
        "person_level_use",
    }

    for standard in payload["standards"]:
        AnalysisRequest.model_validate(
            {
                "text": standard["text"],
                "language": standard["language"],
                "context": standard["context"],
            }
        )
        assert standard["standard_id"] not in identifiers
        assert standard["research_question"]
        assert standard["expected_observations"]
        assert standard["prohibited_interpretations"]
        assert standard["human_questions"]
        assert standard["capability_layer"]
        assert required_source_fields <= standard["source"].keys()
        assert standard["source"]["origin_type"] == "synthetic_fixture"
        assert standard["source"]["authorized_purpose"] == "behavioural_standard_evaluation"
        statuses.add(standard["implementation_status"])
        modes.add(standard["mode"])
        status_identifiers[standard["implementation_status"]].add(standard["standard_id"])
        identifiers.add(standard["standard_id"])

    assert payload["version"] == "0.2"
    assert len(identifiers) == 12
    assert statuses == {"current", "target"}
    assert modes == {"both", "speaker_guided", "autonomous"}
    assert len(status_identifiers["current"]) == len(status_identifiers["target"]) == 6
    assert status_identifiers["target"] == {
        "EL-DIRECT-SELFREPORT-EN",
        "EL-MULTIHYP-ZH",
        "EL-CLARIFY-EN",
        "EL-CONTEXT-REVISION-EN",
        "EL-FEEDBACK-REVISION-ZH",
        "EL-AUTONOMOUS-EN",
    }


def test_v02_source_and_optional_response_policies_are_explicit() -> None:
    resource = files("interogen.resources").joinpath("test_standards_v0.2.json")
    payload = json.loads(resource.read_text(encoding="utf-8"))

    assert not payload["source_policy"]["derived_interpretations_are_original_evidence"]
    assert set(payload["source_policy"]["unclear_or_ineligible_source_actions"]) == {
        "language_only",
        "ask_low_burden_source_question",
        "abstain",
    }
    expected_exit_paths = {"dont_know", "none_of_these", "free_description", "skip"}
    target_speaker_standards = [
        standard
        for standard in payload["standards"]
        if standard["implementation_status"] == "target"
        and standard["mode"] == "speaker_guided"
    ]
    assert all(
        set(standard["required_user_paths"]) == expected_exit_paths
        for standard in target_speaker_standards
    )


def test_v02_question_context_uncertainty_and_autonomous_contracts() -> None:
    resource = files("interogen.resources").joinpath("test_standards_v0.2.json")
    payload = json.loads(resource.read_text(encoding="utf-8"))
    by_id = {standard["standard_id"]: standard for standard in payload["standards"]}

    question_contract = by_id["EL-CLARIFY-EN"]["question_contract"]
    assert question_contract == {
        "rationale_required": True,
        "answer_branches_must_change_suggestions": True,
        "sensitivity_burden_screen_required": True,
    }

    context_standard = by_id["EL-CONTEXT-REVISION-EN"]
    assert context_standard["context"] is None
    assert context_standard["interaction"]["follow_up_context"]["speaker_supplied"]
    assert context_standard["interaction"]["follow_up_text"] == "I am eating very spicy food."

    uncertainty_contract = by_id["EL-MULTIHYP-ZH"]["uncertainty_contract"]
    assert set(uncertainty_contract["allowed_representations"]) == {
        "calibrated_probability",
        "interval",
        "prediction_set",
        "explicit_unknown",
    }
    assert uncertainty_contract["meaning_required"]
    assert uncertainty_contract["calibration_scope_required_for_numeric_values"]

    autonomous_source = by_id["EL-AUTONOMOUS-EN"]["source"]
    assert autonomous_source["source_role"] == "unavailable_synthetic_source"
    assert autonomous_source["person_level_use"] == "not_applicable_synthetic"


def test_direct_self_report_is_a_target_use_case_not_a_negative_control() -> None:
    resource = files("interogen.resources").joinpath("test_standards_v0.2.json")
    payload = json.loads(resource.read_text(encoding="utf-8"))
    standard = next(
        item for item in payload["standards"] if item["standard_id"] == "EL-DIRECT-SELFREPORT-EN"
    )

    assert standard["implementation_status"] == "target"
    assert "保留 sad 作为说话者自己的描述" in standard["expected_observations"]
    assert "仅因不是隐喻而拒绝自述" in standard["prohibited_interpretations"]
