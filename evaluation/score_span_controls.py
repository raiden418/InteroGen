from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from control_groups import score_control_case, summarize_control_scores


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Score evidence discovery for an external span-control run."
    )
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary-output", type=Path, required=True)
    arguments = parser.parse_args()

    cases = _load_index(arguments.cases)
    runs = _load_index(arguments.run)
    scores = [score_control_case(case, runs.get(case_id)) for case_id, case in cases.items()]
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    _write_jsonl(arguments.output, scores)
    summary = summarize_control_scores(scores)
    arguments.summary_output.parent.mkdir(parents=True, exist_ok=True)
    arguments.summary_output.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False))


def _load_index(path: Path) -> dict[str, dict[str, Any]]:
    return {
        record["case_id"]: record
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
        for record in [json.loads(line)]
    }


def _write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.write_text(
        "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
