from __future__ import annotations

import json
from importlib.resources.abc import Traversable
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from interogen.models import InteroGenRecord


def validate_record(record: dict[str, Any]) -> InteroGenRecord:
    return InteroGenRecord.model_validate(record)


def validate_against_schema(
    record: dict[str, Any], schema_path: Path | Traversable
) -> list[str]:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = sorted(
        validator.iter_errors(record),
        key=lambda item: list(item.absolute_path),
    )
    return [
        f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in errors
    ]
