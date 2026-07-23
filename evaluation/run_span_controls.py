from __future__ import annotations

import argparse
import json
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, Protocol

from control_groups import (
    CONTROL_CONTRACT_VERSION,
    GLINER_LABELS,
    normalize_gliner_spans,
    normalize_hitz_spans,
)

DEFAULT_MODELS = {
    "gliner": "urchade/gliner_multi-v2.1",
    "hitz": "HiTZ/deberta-base-metaphor-detection-en",
}


class ControlBackend(Protocol):
    package_version: str

    def predict(self, text: str) -> list[dict[str, Any]]: ...


class GLiNERControl:
    def __init__(self, model_id: str, threshold: float) -> None:
        try:
            from gliner import GLiNER
        except ImportError as exc:
            raise RuntimeError(
                "GLiNER control is not installed; use a separate environment and run "
                "`python -m pip install gliner` after reviewing its dependencies."
            ) from exc
        self.model = GLiNER.from_pretrained(model_id)
        self.threshold = threshold
        self.package_version = _package_version("gliner")

    def predict(self, text: str) -> list[dict[str, Any]]:
        raw = self.model.predict_entities(text, GLINER_LABELS, threshold=self.threshold)
        return normalize_gliner_spans(text, raw)


class HiTZControl:
    def __init__(self, model_id: str, threshold: float) -> None:
        try:
            from transformers import pipeline
        except ImportError as exc:
            raise RuntimeError(
                "HiTZ control dependencies are not installed; use a separate environment and run "
                "`python -m pip install transformers torch` after reviewing them."
            ) from exc
        self.pipeline = pipeline(
            "token-classification",
            model=model_id,
            tokenizer=model_id,
            aggregation_strategy="none",
            ignore_labels=["LABEL_2", "O"],
        )
        self.threshold = threshold
        self.package_version = _package_version("transformers")

    def predict(self, text: str) -> list[dict[str, Any]]:
        raw = [
            item for item in self.pipeline(text) if float(item.get("score", 0)) >= self.threshold
        ]
        return normalize_hitz_spans(text, raw)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run evidence-only external controls without invoking InteroGen mapping."
    )
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--backend", choices=sorted(DEFAULT_MODELS), required=True)
    parser.add_argument("--model")
    parser.add_argument("--threshold", type=float, default=0.5)
    arguments = parser.parse_args()
    if not 0 <= arguments.threshold <= 1:
        parser.error("--threshold must be between 0 and 1")

    model_id = arguments.model or DEFAULT_MODELS[arguments.backend]
    backend = load_backend(arguments.backend, model_id, arguments.threshold)
    cases = _load_jsonl(arguments.cases)
    records = [
        run_case(
            case,
            backend_name=arguments.backend,
            backend=backend,
            model_id=model_id,
            threshold=arguments.threshold,
        )
        for case in cases
    ]
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    _write_jsonl_atomic(arguments.output, records)
    print(f"control results: {arguments.output}")


def load_backend(name: str, model_id: str, threshold: float) -> ControlBackend:
    if name == "gliner":
        return GLiNERControl(model_id, threshold)
    if name == "hitz":
        return HiTZControl(model_id, threshold)
    raise ValueError(f"unsupported control backend: {name}")


def run_case(
    case: dict[str, Any],
    *,
    backend_name: str,
    backend: ControlBackend,
    model_id: str,
    threshold: float,
) -> dict[str, Any]:
    base = {
        "contract_version": CONTROL_CONTRACT_VERSION,
        "case_id": case["case_id"],
        "control_id": backend_name,
        "model_id": model_id,
        "package_version": backend.package_version,
        "settings": {
            "threshold": threshold,
            "labels": GLINER_LABELS if backend_name == "gliner" else ["metaphor"],
        },
    }
    if backend_name == "hitz" and case.get("language") != "en":
        return {
            **base,
            "status": "skipped",
            "spans": [],
            "latency_ms": 0.0,
            "error": "HiTZ control is English-only",
        }

    started = time.perf_counter()
    try:
        spans = backend.predict(case["text"])
    except Exception as exc:  # preserve a complete matrix while keeping the error auditable
        return {
            **base,
            "status": "error",
            "spans": [],
            "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "error": f"{type(exc).__name__}: {exc}",
        }
    return {
        **base,
        "status": "ok",
        "spans": spans,
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
        "error": None,
    }


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def _write_jsonl_atomic(path: Path, records: list[dict[str, Any]]) -> None:
    content = "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def _package_version(package: str) -> str:
    try:
        return version(package)
    except PackageNotFoundError:
        return "unknown"


if __name__ == "__main__":
    main()
