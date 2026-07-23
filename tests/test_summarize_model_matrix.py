import json
from pathlib import Path

from evaluation.summarize_model_matrix import summarize_matrix


def test_matrix_summary_preserves_failures_and_variance(tmp_path: Path) -> None:
    model_dir = tmp_path / "small-model"
    model_dir.mkdir()
    manifest = {
        "comparison_manifest_sha256": "a" * 64,
        "cases_sha256": "b" * 64,
        "runs": [
            {
                "model": "small:model",
                "repeat": 1,
                "output": str(model_dir / "repeat-01.jsonl"),
            }
        ],
    }
    (tmp_path / "matrix-run-manifest.json").write_text(json.dumps(manifest))
    (model_dir / "repeat-01-summary.json").write_text(
        json.dumps({"passed": 1, "total": 2})
    )
    (model_dir / "repeat-01-validation.jsonl").write_text(
        json.dumps(
            {
                "case_id": "one",
                "machine_pass": True,
                "checks": {"structured_result": True},
            }
        )
        + "\n"
        + json.dumps(
            {
                "case_id": "two",
                "machine_pass": False,
                "checks": {"structured_result": False},
            }
        )
        + "\n"
    )
    (model_dir / "repeat-01.jsonl").write_text(
        json.dumps(
            {
                "case_id": "one",
                "result": {
                    "abstained": False,
                    "parser_output": {
                        "gate": {"action": "analyze"},
                        "evidence_spans": [{"text": "heavy"}],
                        "alternative_readings": [],
                    },
                },
                "error": None,
                "attempt_count": 1,
                "retry_count": 0,
                "attempt_errors": [],
            }
        )
        + "\n"
        + json.dumps(
            {
                "case_id": "two",
                "result": None,
                "error": "invalid JSON",
                "attempt_count": 3,
                "retry_count": 2,
                "attempt_errors": ["invalid JSON"] * 3,
            }
        )
        + "\n"
    )

    summary = summarize_matrix(tmp_path)["models"]["small:model"]

    assert summary["machine_pass_mean"] == 1
    assert summary["final_structured_error_count"] == 1
    assert summary["failed_check_counts"] == {"structured_result": 1}
    assert summary["cross_repeat_identical_case_count"] == 2
    assert summary["attempt_metadata_records"] == 2
    assert summary["first_attempt_success_count"] == 1
    assert summary["total_attempt_count"] == 4
    assert summary["non_asserted_mapping_leak_count"] == 0
