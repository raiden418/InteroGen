from __future__ import annotations

import json
from pathlib import Path
from typing import Any

EMBEDDED_DATA_TOKENS = {
    "__INTEROGEN_CASES_JSON__": "cases",
    "__INTEROGEN_RUNS_JSON__": "runs",
    "__INTEROGEN_REVIEW_JSON__": "review",
}


def render_manual_report(
    template_path: Path,
    cases: list[dict[str, Any]],
    runs: list[dict[str, Any]],
    review: dict[str, Any] | None = None,
) -> str:
    """Embed test data in the standalone manual-review HTML template."""
    report = template_path.read_text(encoding="utf-8")
    values: dict[str, Any] = {
        "cases": cases,
        "runs": runs,
        "review": review or {},
    }
    for token, value_name in EMBEDDED_DATA_TOKENS.items():
        if token not in report:
            raise ValueError(f"report template is missing token: {token}")
        report = report.replace(token, _safe_json(values[value_name]), 1)
    return report


def _safe_json(value: Any) -> str:
    serialized = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return (
        serialized.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
