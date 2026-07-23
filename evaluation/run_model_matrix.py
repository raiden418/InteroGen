from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

RUNNER = Path(__file__).with_name("run_local_model_cases.py")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("evaluation/model-comparison-v0.3.json"),
    )
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:18080/v1")
    parser.add_argument("--role", action="append", dest="roles")
    parser.add_argument("--repeats", type=int)
    parser.add_argument("--dry-run", action="store_true")
    arguments = parser.parse_args()

    manifest = json.loads(arguments.manifest.read_text(encoding="utf-8"))
    repeats = arguments.repeats or manifest["fixed_conditions"]["required_repeats"]
    if repeats < 1:
        parser.error("--repeats must be positive")
    plan = build_execution_plan(
        manifest,
        arguments.cases,
        arguments.output_dir,
        arguments.base_url,
        repeats,
        set(arguments.roles or []),
    )
    write_run_manifest(arguments.output_dir, arguments.manifest, arguments.cases, plan)
    for item in plan:
        print(" ".join(item["command"]), flush=True)
        if not arguments.dry_run:
            subprocess.run(item["command"], check=True)


def build_execution_plan(
    manifest: dict[str, Any],
    cases: Path,
    output_dir: Path,
    base_url: str,
    repeats: int,
    roles: set[str] | None = None,
) -> list[dict[str, Any]]:
    selected_roles = roles or set()
    temperature = float(manifest.get("fixed_conditions", {}).get("temperature", 0.1))
    plan = []
    for entry in manifest["models"]:
        if selected_roles and entry["role"] not in selected_roles:
            continue
        model = entry["model"]
        model_dir = output_dir / slugify(model)
        for repeat in range(1, repeats + 1):
            stem = f"repeat-{repeat:02d}"
            output = model_dir / f"{stem}.jsonl"
            report = model_dir / f"{stem}.html"
            command = [
                sys.executable,
                str(RUNNER),
                "--cases",
                str(cases),
                "--output",
                str(output),
                "--report",
                str(report),
                "--base-url",
                base_url,
                "--model",
                model,
                "--temperature",
                str(temperature),
                "--restart",
            ]
            plan.append(
                {
                    "role": entry["role"],
                    "model": model,
                    "repeat": repeat,
                    "output": str(output),
                    "report": str(report),
                    "command": command,
                }
            )
    return plan


def write_run_manifest(
    output_dir: Path,
    comparison_manifest: Path,
    cases: Path,
    plan: list[dict[str, Any]],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "matrix-run-manifest.json"
    existing_runs: list[dict[str, Any]] = []
    if destination.exists():
        existing = json.loads(destination.read_text(encoding="utf-8"))
        if existing.get("comparison_manifest_sha256") != sha256(comparison_manifest):
            raise ValueError("existing run manifest uses a different comparison manifest")
        if existing.get("cases_sha256") != sha256(cases):
            raise ValueError("existing run manifest uses a different case file")
        existing_runs = existing.get("runs", [])
    new_runs = [
        {
            **{key: value for key, value in item.items() if key != "command"},
            "inference_source": "live_run",
            "inference_runner_sha256": sha256(RUNNER),
        }
        for item in plan
    ]
    merged = {
        (item["model"], item["repeat"]): item for item in [*existing_runs, *new_runs]
    }
    comparison = json.loads(comparison_manifest.read_text(encoding="utf-8"))
    prompt_version = comparison.get("fixed_conditions", {}).get("prompt_version")
    prompt_path = prompt_path_for_version(prompt_version)
    payload = {
        "format_version": "0.3",
        "comparison_protocol_version": comparison.get("protocol_version"),
        "fixed_conditions": comparison.get("fixed_conditions", {}),
        "comparison_manifest": str(comparison_manifest),
        "comparison_manifest_sha256": sha256(comparison_manifest),
        "prompt_sha256": sha256(prompt_path) if prompt_path is not None else None,
        "runner_sha256": sha256(RUNNER),
        "scorer_sha256": sha256(Path(__file__).with_name("score_local_model_cases.py")),
        "cases": str(cases),
        "cases_sha256": sha256(cases),
        "planned_run_count": len(merged),
        "runs": [merged[key] for key in sorted(merged)],
    }
    destination.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def prompt_path_for_version(version: str | None) -> Path | None:
    if not version or not version.startswith("metaphor-parser-"):
        return None
    path = Path("src/interogen/resources/prompts") / (
        version.replace("metaphor-parser-", "metaphor_parser_") + ".md"
    )
    return path if path.is_file() else None


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9._-]+", "-", value.lower()).strip("-")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    main()
