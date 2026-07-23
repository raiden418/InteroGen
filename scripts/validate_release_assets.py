from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from interogen.models import InteroGenRecord

ROOT = Path(__file__).parents[1]
RECORD_SCHEMAS = {
    version: ROOT / "schemas" / f"interogen-record-v{version}.schema.json"
    for version in ("0.1", "0.2", "0.3", "0.4")
}
PARSER_SCHEMA = ROOT / "schemas" / "parser-output-v0.4.schema.json"


def main() -> None:
    parser_schema = load_json(PARSER_SCHEMA)
    Draft202012Validator.check_schema(parser_schema)
    validators = {}
    for version, path in RECORD_SCHEMAS.items():
        schema = load_json(path)
        Draft202012Validator.check_schema(schema)
        validators[version] = Draft202012Validator(schema)

    schema_examples = [
        load_json(path) for path in sorted((ROOT / "schemas" / "examples").glob("*.json"))
    ]
    pilot_records = load_jsonl(ROOT / "datasets" / "pilot-v0.1" / "examples.jsonl")
    check_release_metadata(schema_examples, expected_license="Apache-2.0")
    check_release_metadata(pilot_records, expected_license="CC0-1.0")
    records = [*schema_examples, *pilot_records]
    for record in records:
        InteroGenRecord.model_validate(record)
        version = record.get("schema_version")
        validator = validators.get(version)
        if validator is None:
            raise SystemExit(f"record uses unsupported schema version: {version}")
        errors = list(validator.iter_errors(record))
        if errors:
            record_id = record.get("record_id")
            raise SystemExit(
                f"record {record_id} failed JSON Schema: {errors[0].message}"
            )
    print(f"validated {len(validators) + 1} schemas and {len(records)} records")


def check_release_metadata(records: list[dict[str, Any]], expected_license: str) -> None:
    for record in records:
        record_id = record.get("record_id", "<unknown>")
        if record.get("source_type") != "synthetic_example":
            raise SystemExit(f"record {record_id} is not declared synthetic")
        if record.get("consent_tier") != "public_example":
            raise SystemExit(f"record {record_id} is not a public example")
        provenance = record.get("provenance") or {}
        if provenance.get("license") != expected_license:
            raise SystemExit(
                f"record {record_id} must use {expected_license} in this release directory"
            )
        if provenance.get("review_status") not in {"reviewed", "approved"}:
            raise SystemExit(f"record {record_id} has not completed release review")


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


if __name__ == "__main__":
    main()
