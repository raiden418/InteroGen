import json
from pathlib import Path

import pytest

from evaluation.rescore_model_matrix import rescore_matrix, verify_same_inference_inputs


def test_rescore_rejects_changed_inference_input() -> None:
    source = {"one": {"text": "heavy", "language": "en", "context": None}}
    changed = {"one": {"text": "light", "language": "en", "context": None}}

    with pytest.raises(ValueError, match="rerun the model"):
        verify_same_inference_inputs(source, changed)


def test_rescore_records_frozen_output_provenance(tmp_path: Path) -> None:
    source_cases = tmp_path / "source-cases.jsonl"
    cases = tmp_path / "cases.jsonl"
    source_case = {
        "case_id": "one",
        "group": "literal_control",
        "language": "en",
        "text": "The box is heavy.",
        "context": None,
        "expected": {},
    }
    rescored_case = {
        **source_case,
        "expected": {
            "abstention": "required",
            "required_evidence": [],
            "forbidden_evidence": [],
            "required_domains": [],
            "forbidden_terms": [],
            "required_gate_actions": ["abstain"],
            "mapping_eligible": False,
            "maximum_evidence_spans": 0,
        },
    }
    source_cases.write_text(json.dumps(source_case) + "\n", encoding="utf-8")
    cases.write_text(json.dumps(rescored_case) + "\n", encoding="utf-8")
    source_dir = tmp_path / "source"
    model_dir = source_dir / "model"
    model_dir.mkdir(parents=True)
    output = model_dir / "repeat-01.jsonl"
    output.write_text(
        json.dumps(
            {
                "case_id": "one",
                "result": {
                    "abstained": True,
                    "parser_output": {
                        "gate": {"action": "abstain", "mapping_eligible": False},
                        "evidence_spans": [],
                        "physical_features": [],
                        "alternative_readings": [],
                        "warnings": [],
                    },
                    "candidates": [],
                },
                "error": None,
            }
        )
        + "\n",
        encoding="utf-8",
    )
    (source_dir / "matrix-run-manifest.json").write_text(
        json.dumps(
            {
                "runs": [
                    {
                        "role": "baseline",
                        "model": "model",
                        "repeat": 1,
                        "output": str(output),
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    comparison = tmp_path / "comparison.json"
    comparison.write_text(
        json.dumps(
            {
                "protocol_version": "test",
                "fixed_conditions": {"prompt_version": None},
            }
        ),
        encoding="utf-8",
    )
    destination = tmp_path / "rescored"

    rescore_matrix(source_dir, source_cases, comparison, cases, destination)

    manifest = json.loads((destination / "matrix-run-manifest.json").read_text())
    assert manifest["runs"][0]["inference_source"] == "frozen_output_rescore"
    summary = json.loads((destination / "model" / "repeat-01-summary.json").read_text())
    assert summary["hard_gate_passed"] == 1
