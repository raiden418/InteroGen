from evaluation.audit_input_gate import audit_records


def test_gate_audit_reports_actions_without_copying_private_text() -> None:
    records = [
        {
            "source_case_id": "self-metaphor",
            "language": "zh",
            "text": "我胸口像压了一块石头。",
            "context": None,
        },
        {
            "source_case_id": "artifact",
            "language": "en",
            "text": "The phone feels heavy.",
            "context": None,
        },
    ]

    decisions, summary = audit_records(records)

    assert [item["gate"]["action"] for item in decisions] == ["analyze", "evidence_only"]
    assert all("text" not in item for item in decisions)
    assert summary["automatic_mapping_rate"] == 0.5
    assert summary["manual_review_rate"] == 0.0


def test_other_pronoun_does_not_match_qita() -> None:
    records = [
        {
            "source_case_id": "qita",
            "language": "zh",
            "text": "其他合理解释仍然开放。",
            "context": None,
        }
    ]

    decisions, _ = audit_records(records)

    assert decisions[0]["gate"]["target"] != "other_person"
