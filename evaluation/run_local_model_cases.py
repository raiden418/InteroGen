from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from interogen.engine import InteroGenEngine
from interogen.manual_report import render_manual_report
from interogen.models import AnalysisContext, AnalysisRequest
from interogen.parsers.base import ParserError
from interogen.parsers.llm import LLMParserSettings, OpenAICompatibleMetaphorParser

DEFAULT_REPORT_TEMPLATE = (
    Path(__file__).parent / "manual" / "local-model-review-template-v0.1.html"
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--report-template", type=Path, default=DEFAULT_REPORT_TEMPLATE)
    parser.add_argument("--base-url", default="http://127.0.0.1:18080/v1")
    parser.add_argument("--model", default="interogen-qwen3:4b-q4")
    parser.add_argument("--temperature", type=float, default=0.1)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--retry-delay", type=float, default=3.0)
    parser.add_argument(
        "--restart",
        action="store_true",
        help="discard an existing checkpoint instead of resuming successful cases",
    )
    arguments = parser.parse_args()
    if arguments.retries < 0:
        parser.error("--retries must be zero or greater")
    if arguments.retry_delay < 0:
        parser.error("--retry-delay must be zero or greater")
    if not 0 <= arguments.temperature <= 2:
        parser.error("--temperature must be between 0 and 2")

    metaphor_parser = OpenAICompatibleMetaphorParser(
        LLMParserSettings(
            base_url=arguments.base_url,
            model=arguments.model,
            temperature=arguments.temperature,
        )
    )
    engine = InteroGenEngine(parser=metaphor_parser)
    cases = [
        json.loads(line)
        for line in arguments.cases.read_text(encoding="utf-8").splitlines()
        if line
    ]
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    report_path = arguments.report or arguments.output.with_suffix(".html")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    records = {} if arguments.restart else load_existing_records(arguments.output)
    write_checkpoint(arguments.output, cases, records)
    write_report(
        report_path,
        arguments.report_template,
        cases,
        records,
        arguments.model,
        metaphor_parser.prompt_version,
        arguments.output.stem,
    )

    for case in cases:
        existing = records.get(case["case_id"])
        if existing and existing.get("result") is not None:
            print(f"{case['case_id']}: resumed", flush=True)
            continue
        context = AnalysisContext.model_validate(case["context"]) if case["context"] else None
        request = AnalysisRequest(
            text=case["text"],
            language=case["language"],
            context=context,
        )
        record = run_case_with_retries(
            engine,
            request,
            case_id=case["case_id"],
            model_id=arguments.model,
            inference_settings={
                "temperature": metaphor_parser.settings.temperature,
                "max_tokens": metaphor_parser.settings.max_tokens,
                "reasoning_effort": metaphor_parser.settings.reasoning_effort,
            },
            retries=arguments.retries,
            retry_delay=arguments.retry_delay,
        )
        records[case["case_id"]] = record
        write_checkpoint(arguments.output, cases, records)
        write_report(
            report_path,
            arguments.report_template,
            cases,
            records,
            arguments.model,
            metaphor_parser.prompt_version,
            arguments.output.stem,
        )
        print(f"{case['case_id']}: {'ok' if record['result'] else 'error'}", flush=True)

    print(f"results: {arguments.output}")
    print(f"review report: {report_path}")


def run_case_with_retries(
    engine: Any,
    request: AnalysisRequest,
    *,
    case_id: str,
    model_id: str,
    inference_settings: dict[str, Any],
    retries: int,
    retry_delay: float,
) -> dict[str, Any]:
    record: dict[str, Any] | None = None
    attempt_errors: list[str] = []
    attempt_latency_ms: list[float] = []
    invalid_raw_outputs: list[dict[str, Any]] = []
    for attempt in range(retries + 1):
        attempt_started = time.perf_counter()
        try:
            result = engine.analyze(request)
            attempt_latency_ms.append(round((time.perf_counter() - attempt_started) * 1000, 2))
            record = {
                "case_id": case_id,
                "model_id": model_id,
                "result": result.model_dump(mode="json"),
                "error": None,
                "attempt_count": attempt + 1,
                "retry_count": attempt,
                "attempt_errors": attempt_errors,
                "attempt_latency_ms": attempt_latency_ms,
                "latency_ms": round(sum(attempt_latency_ms), 2),
                "invalid_raw_outputs": invalid_raw_outputs,
                "inference_settings": inference_settings,
            }
            break
        except ParserError as exc:
            attempt_latency_ms.append(round((time.perf_counter() - attempt_started) * 1000, 2))
            attempt_errors.append(str(exc))
            if exc.raw_output is not None:
                invalid_raw_outputs.append({"attempt": attempt + 1, "output": exc.raw_output})
            record = {
                "case_id": case_id,
                "model_id": model_id,
                "result": None,
                "error": str(exc),
                "attempt_count": attempt + 1,
                "retry_count": attempt,
                "attempt_errors": attempt_errors.copy(),
                "attempt_latency_ms": attempt_latency_ms.copy(),
                "latency_ms": round(sum(attempt_latency_ms), 2),
                "invalid_raw_outputs": invalid_raw_outputs.copy(),
                "retryable_error": exc.retryable,
                "inference_settings": inference_settings,
            }
            if not exc.retryable:
                break
            if attempt < retries:
                print(f"{case_id}: retry {attempt + 1}/{retries}", flush=True)
                time.sleep(retry_delay)
    assert record is not None
    return record


def load_existing_records(path: Path) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    return {
        record["case_id"]: record
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
        for record in [json.loads(line)]
    }


def write_checkpoint(
    path: Path,
    cases: list[dict[str, Any]],
    records: dict[str, dict[str, Any]],
) -> None:
    ordered = [records[case["case_id"]] for case in cases if case["case_id"] in records]
    content = "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in ordered)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def write_report(
    report_path: Path,
    template_path: Path,
    cases: list[dict[str, Any]],
    records: dict[str, dict[str, Any]],
    model: str,
    prompt_version: str,
    run_id: str,
) -> None:
    ordered = [records[case["case_id"]] for case in cases if case["case_id"] in records]
    review = {
        "metadata": {
            "model_id": model,
            "prompt_version": prompt_version,
            "run_id": run_id,
        }
    }
    content = render_manual_report(template_path, cases, ordered, review)
    temporary = report_path.with_name(f".{report_path.name}.tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(report_path)


if __name__ == "__main__":
    main()
