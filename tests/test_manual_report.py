import json
from pathlib import Path

import pytest

from interogen.manual_report import render_manual_report

TEMPLATE = (
    Path(__file__).parents[1]
    / "evaluation"
    / "manual"
    / "local-model-review-template-v0.1.html"
)


def test_manual_report_embeds_data_without_script_injection() -> None:
    hostile = "</script><script>alert('unsafe')</script>"
    report = render_manual_report(
        TEMPLATE,
        cases=[{"case_id": "LM-TEST", "text": hostile}],
        runs=[{"case_id": "LM-TEST", "error": hostile}],
        review={"metadata": {"reviewer": hostile}},
    )

    assert "__INTEROGEN_CASES_JSON__" not in report
    assert "__INTEROGEN_RUNS_JSON__" not in report
    assert "__INTEROGEN_REVIEW_JSON__" not in report
    assert hostile not in report
    assert "\\u003c/script\\u003e\\u003cscript\\u003e" in report
    assert '"case_id":"LM-TEST"' in report


def test_manual_report_rejects_template_without_tokens(tmp_path: Path) -> None:
    incomplete = tmp_path / "incomplete.html"
    incomplete.write_text("<html></html>", encoding="utf-8")

    with pytest.raises(ValueError, match="missing token"):
        render_manual_report(incomplete, [], [])


def test_embedded_json_is_valid_after_unescaping() -> None:
    report = render_manual_report(
        TEMPLATE,
        cases=[{"case_id": "LM-TEST", "text": "胸口发紧"}],
        runs=[],
    )
    marker = '<script type="application/json" id="embedded-cases">'
    payload = report.split(marker, 1)[1].split("</script>", 1)[0]

    assert json.loads(payload) == [{"case_id": "LM-TEST", "text": "胸口发紧"}]
