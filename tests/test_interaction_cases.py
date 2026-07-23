import json
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_interaction_cases_cover_both_modes_and_core_loop() -> None:
    path = ROOT / "evaluation" / "interaction-cases-v0.1.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]

    identifiers = {case["case_id"] for case in cases}
    capabilities = {case["capability"] for case in cases}
    modes = {case["mode"] for case in cases}

    assert len(identifiers) == len(cases) == 12
    assert modes == {"speaker_guided", "autonomous"}
    assert {
        "direct_self_report",
        "multiple_hypotheses",
        "active_clarification",
        "feedback_revision",
        "context_revision",
        "bounded_autonomous_interpretation",
    } == capabilities
    for capability in capabilities:
        assert {case["language"] for case in cases if case["capability"] == capability} == {
            "en",
            "zh",
        }
    assert all(case["turns"] and case["expected"] for case in cases)
    assert all(case["current_status"] == "target_not_implemented" for case in cases)


def test_interaction_cases_define_source_role_and_optional_user_paths() -> None:
    path = ROOT / "evaluation" / "interaction-cases-v0.1.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]

    required_source_fields = {
        "origin_type",
        "source_role",
        "authorized_purpose",
        "person_level_use",
    }
    required_exit_paths = {"dont_know", "none_of_these", "free_description", "skip"}

    assert all(required_source_fields <= case["source"].keys() for case in cases)
    assert all(case["source"]["origin_type"] == "synthetic_fixture" for case in cases)
    assert all(case["source"]["authorized_purpose"] == "closed_loop_evaluation" for case in cases)
    speaker_cases = [case for case in cases if case["mode"] == "speaker_guided"]
    assert all(
        set(case["expected"]["user_exit_paths_required"]) == required_exit_paths
        for case in speaker_cases
    )


def test_revision_cases_require_recomputation_and_lineage() -> None:
    path = ROOT / "evaluation" / "interaction-cases-v0.1.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    revision_cases = [case for case in cases if case["capability"].endswith("revision")]

    assert len(revision_cases) == 4
    assert all(case["expected"]["recomputation_required"] for case in revision_cases)
    assert all(case["expected"]["change_history_required"] for case in revision_cases)


def test_questions_and_context_cases_have_observable_branch_rules() -> None:
    path = ROOT / "evaluation" / "interaction-cases-v0.1.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]

    clarification_cases = [case for case in cases if case["capability"] == "active_clarification"]
    assert all(case["expected"]["question_rationale_required"] for case in clarification_cases)
    assert all(
        case["expected"]["answer_branches_change_suggestions"] for case in clarification_cases
    )
    assert all(
        case["expected"]["sensitivity_burden_screen_required"] for case in clarification_cases
    )

    context_cases = [case for case in cases if case["capability"] == "context_revision"]
    assert all(
        case["expected"]["initial_person_level_interpretation"] == "defer"
        for case in context_cases
    )
    assert all(case["expected"]["literal_reading_retained_after_context"] for case in context_cases)


def test_autonomous_cases_require_authorised_attributed_sources() -> None:
    path = ROOT / "evaluation" / "interaction-cases-v0.1.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    autonomous_cases = [case for case in cases if case["mode"] == "autonomous"]

    assert len(autonomous_cases) == 2
    assert all(case["expected"]["authorized_source_required"] for case in autonomous_cases)
    assert all(case["expected"]["source_attribution_retained"] for case in autonomous_cases)
    assert all(not case["expected"]["speaker_confirmation_fabricated"] for case in autonomous_cases)
