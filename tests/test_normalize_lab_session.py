from evaluation.normalize_lab_session import normalize_export


def test_legacy_session_preserves_missing_uncertainty_as_unknown() -> None:
    payload = {
        "format_version": "0.1",
        "export_scope": "session",
        "runs": [
            {
                "run_id": "run-1",
                "standard_id": "custom",
                "request": {"text": "胸口很重", "language": "zh"},
                "result": {"abstained": False},
                "feedback": {
                    "speaker_correction": "只是近似表达",
                    "self_report": {"pleasantness": -0.4, "activation": 0.1},
                },
            }
        ],
    }

    records, summary = normalize_export(payload)

    feedback = records[0]["feedback"]
    assert feedback["interpretation_correction"] == "只是近似表达"
    assert feedback["self_report"]["dimension_confidence"] is None
    assert feedback["self_report"]["expression_fit"] is None
    assert "dimension_confidence_missing" in records[0]["normalization_flags"]
    assert summary["source_format_version"] == "0.1"


def test_v02_session_preserves_explicit_observation_quality() -> None:
    payload = {
        "format_version": "0.2",
        "export_scope": "current_run",
        "run_id": "run-2",
        "feedback": {
            "respondent_role": "author_retrospective",
            "self_report": {
                "pleasantness": -0.3,
                "activation": 0.2,
                "report_basis": "distant_retrospective",
                "dimension_confidence": 0.3,
                "expression_fit": 0.6,
            },
        },
    }

    records, summary = normalize_export(payload)

    assert records[0]["normalization_flags"] == []
    assert summary["self_report_basis_counts"] == {"distant_retrospective": 1}
