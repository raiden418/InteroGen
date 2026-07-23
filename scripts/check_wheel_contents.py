from __future__ import annotations

import sys
from pathlib import Path
from zipfile import ZipFile

REQUIRED_SUFFIXES = {
    "interogen/schemas/interogen-record-v0.1.schema.json",
    "interogen/schemas/interogen-record-v0.2.schema.json",
    "interogen/schemas/interogen-record-v0.3.schema.json",
    "interogen/schemas/interogen-record-v0.4.schema.json",
    "interogen/schemas/input-gate-v0.1.schema.json",
    "interogen/schemas/language-evidence-feedback-v0.2.schema.json",
    "interogen/schemas/parser-output-v0.1.schema.json",
    "interogen/schemas/parser-output-v0.2.schema.json",
    "interogen/schemas/parser-output-v0.3.schema.json",
    "interogen/schemas/parser-output-v0.4.schema.json",
    "interogen/resources/mapping_v0.1.yaml",
    "interogen/resources/language_evidence_lab.html",
    "interogen/resources/prompts/metaphor_parser_v0.1.md",
    "interogen/resources/prompts/metaphor_parser_v0.2.md",
    "interogen/resources/prompts/metaphor_parser_v0.3.md",
    "interogen/resources/rules/en.yaml",
    "interogen/resources/rules/zh.yaml",
    "interogen/resources/test_standards_v0.1.json",
    "interogen/resources/test_standards_v0.2.json",
}


def main() -> None:
    wheel = Path(sys.argv[1])
    with ZipFile(wheel) as archive:
        names = set(archive.namelist())
    missing = REQUIRED_SUFFIXES - names
    if missing:
        raise SystemExit(f"wheel is missing package resources: {sorted(missing)}")
    print(f"wheel contains {len(names)} files and all required resources")


if __name__ == "__main__":
    main()
