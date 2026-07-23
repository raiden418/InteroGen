from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any

try:
    from evaluation.run_model_matrix import RUNNER, prompt_path_for_version, sha256
    from evaluation.score_local_model_cases import load_index, score_case, summarize_scores
except ModuleNotFoundError:
    from run_model_matrix import RUNNER, prompt_path_for_version, sha256
    from score_local_model_cases import load_index, score_case, summarize_scores

SCORER = Path(__file__).with_name("score_local_model_cases.py")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--source-cases", type=Path, required=True)
    parser.add_argument("--comparison", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    arguments = parser.parse_args()

    rescore_matrix(
        arguments.source_dir,
        arguments.source_cases,
        arguments.comparison,
        arguments.cases,
        arguments.output_dir,
    )
    print(arguments.output_dir / "matrix-run-manifest.json")


def rescore_matrix(
    source_dir: Path,
    source_cases_path: Path,
    comparison_path: Path,
    cases_path: Path,
    output_dir: Path,
) -> None:
    source_manifest_path = source_dir / "matrix-run-manifest.json"
    source_manifest = json.loads(source_manifest_path.read_text(encoding="utf-8"))
    comparison = json.loads(comparison_path.read_text(encoding="utf-8"))
    source_cases = load_index(source_cases_path)
    cases = load_index(cases_path)
    verify_same_inference_inputs(source_cases, cases)

    output_dir.mkdir(parents=True, exist_ok=True)
    source_manifest_digest = sha256(source_manifest_path)
    rescored_runs: list[dict[str, Any]] = []
    for source_run in source_manifest["runs"]:
        source_output = Path(source_run["output"])
        model_dir = output_dir / source_output.parent.name
        model_dir.mkdir(parents=True, exist_ok=True)
        output = model_dir / source_output.name
        shutil.copyfile(source_output, output)
        runs = load_index(output)
        scores = [score_case(cases[case_id], runs.get(case_id)) for case_id in cases]
        validation = output.with_name(f"{output.stem}-validation.jsonl")
        validation.write_text(
            "".join(json.dumps(score, ensure_ascii=False) + "\n" for score in scores),
            encoding="utf-8",
        )
        summary = output.with_name(f"{output.stem}-summary.json")
        summary.write_text(
            json.dumps(summarize_scores(cases, scores), ensure_ascii=False, indent=2)
            + "\n",
            encoding="utf-8",
        )
        rescored_runs.append(
            {
                "role": source_run["role"],
                "model": source_run["model"],
                "repeat": source_run["repeat"],
                "output": str(output),
                "report": None,
                "inference_source": "frozen_output_rescore",
                "source_output": str(source_output),
                "source_output_sha256": sha256(source_output),
                "source_run_manifest_sha256": source_manifest_digest,
                "source_prompt_sha256": source_manifest.get("prompt_sha256"),
                "source_runner_sha256": source_manifest.get("runner_sha256"),
                "source_scorer_sha256": source_manifest.get("scorer_sha256"),
            }
        )

    prompt_version = comparison.get("fixed_conditions", {}).get("prompt_version")
    prompt_path = prompt_path_for_version(prompt_version)
    payload = {
        "format_version": "0.3.1",
        "comparison_protocol_version": comparison.get("protocol_version"),
        "fixed_conditions": comparison.get("fixed_conditions", {}),
        "comparison_manifest": str(comparison_path),
        "comparison_manifest_sha256": sha256(comparison_path),
        "prompt_sha256": sha256(prompt_path) if prompt_path is not None else None,
        "runner_sha256": sha256(RUNNER),
        "scorer_sha256": sha256(SCORER),
        "cases": str(cases_path),
        "cases_sha256": sha256(cases_path),
        "planned_run_count": len(rescored_runs),
        "runs": rescored_runs,
    }
    (output_dir / "matrix-run-manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def verify_same_inference_inputs(
    source_cases: dict[str, dict[str, Any]],
    cases: dict[str, dict[str, Any]],
) -> None:
    if source_cases.keys() != cases.keys():
        raise ValueError("case identifiers differ; frozen outputs cannot be rescored")
    inference_fields = ("text", "language", "context")
    for case_id in source_cases:
        for field in inference_fields:
            if source_cases[case_id].get(field) != cases[case_id].get(field):
                raise ValueError(
                    f"{case_id} changed inference field {field!r}; rerun the model instead"
                )
if __name__ == "__main__":
    main()
