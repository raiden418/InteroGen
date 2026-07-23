from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT = Path(__file__).parents[1]
SPEC = spec_from_file_location(
    "control_groups",
    ROOT / "evaluation" / "control_groups.py",
)
assert SPEC and SPEC.loader
CONTROLS = module_from_spec(SPEC)
SPEC.loader.exec_module(CONTROLS)


def test_gliner_normalization_uses_canonical_source_offsets() -> None:
    text = "My chest feels packed with wet cotton."
    spans = CONTROLS.normalize_gliner_spans(
        text,
        [
            {
                "text": "untrusted text",
                "start": 15,
                "end": 21,
                "label": "pressure or constraint image",
                "score": 0.8,
            },
            {"start": -1, "end": 4, "label": "invalid", "score": 1.0},
        ],
    )

    assert spans == [
        {
            "text": "packed",
            "start": 15,
            "end": 21,
            "label": "pressure or constraint image",
            "score": 0.8,
        }
    ]


def test_hitz_normalization_merges_bio_tokens_and_excludes_outside_tokens() -> None:
    text = "The heavy sky pressed down."
    spans = CONTROLS.normalize_hitz_spans(
        text,
        [
            {"entity": "LABEL_2", "start": 0, "end": 3, "score": 0.99},
            {"entity": "LABEL_0", "start": 4, "end": 9, "score": 0.8},
            {"entity": "LABEL_1", "start": 10, "end": 13, "score": 0.6},
            {"entity": "B-METAPHOR", "start": 14, "end": 21, "score": 0.9},
        ],
    )

    assert spans == [
        {
            "text": "heavy sky",
            "start": 4,
            "end": 13,
            "label": "metaphor",
            "score": 0.7,
        },
        {
            "text": "pressed",
            "start": 14,
            "end": 21,
            "label": "metaphor",
            "score": 0.9,
        },
    ]


def test_control_score_reports_coverage_without_full_pipeline_pass() -> None:
    text = "My chest feels packed with wet cotton."
    case = {
        "case_id": "example",
        "group": "basic_evidence",
        "text": text,
        "expected": {
            "required_evidence": ["packed", "wet cotton"],
            "forbidden_evidence": [],
        },
    }
    run = {
        "status": "ok",
        "spans": [
            {"text": "packed", "start": 15, "end": 21},
            {"text": "cotton", "start": 31, "end": 37},
        ],
    }

    score = CONTROLS.score_control_case(case, run)

    assert score["exact_offsets"]
    assert score["required_items_touched"] == 2
    assert score["required_item_coverages"] == [1.0, 0.6]
    assert score["required_character_recall"] == 0.8
    assert "machine_pass" not in score


def test_control_summary_separates_skips_and_literal_clean_rate() -> None:
    scores = [
        {
            "status": "ok",
            "required_item_count": 1,
            "required_character_recall": 0.5,
            "no_evidence_control": False,
            "no_evidence_control_clean": None,
            "exact_offsets": True,
        },
        {
            "status": "ok",
            "required_item_count": 0,
            "required_character_recall": 1.0,
            "no_evidence_control": True,
            "no_evidence_control_clean": False,
            "exact_offsets": True,
        },
        {"status": "skipped"},
    ]

    summary = CONTROLS.summarize_control_scores(scores)

    assert summary == {
        "contract_version": "0.1",
        "total": 3,
        "completed": 2,
        "skipped": 1,
        "errors_or_missing": 0,
        "mean_required_character_recall": 0.5,
        "no_evidence_control_clean_rate": 0.0,
        "exact_offset_rate": 1.0,
    }
