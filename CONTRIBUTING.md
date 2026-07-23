# Contributing to InteroGen

InteroGen welcomes code, documentation, synthetic fixtures, schema review, and reproducibility work. It does **not** currently accept personal narratives, participant data, health records, scraped conversations, or community language datasets.

## Before opening a contribution

1. Read `README.md`, `DATA_GOVERNANCE.md`, `PROHIBITED_USE.md`, and `CODE_OF_CONDUCT.md`.
2. Search existing issues and keep each change focused.
3. For a new schema field, metaphor domain, language variety, or mapping coefficient, open a design issue before implementation.
4. Confirm that every added text example is synthetic, public domain, or otherwise documented and licensed for redistribution.

## Development setup

```bash
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,api]"
```

Run the release checks:

```bash
ruff check src tests evaluation
pytest --cov=interogen --cov-report=term-missing --cov-fail-under=80
interogen validate-record schemas/examples/en-synthetic.json
interogen validate-record schemas/examples/zh-synthetic.json
interogen benchmark evaluation/fixtures/rule-baseline-v0.1.jsonl
python -m build
```

## Code contributions

- Support Python 3.11 and later.
- Preserve strict Pydantic validation and explicit abstention paths.
- Keep rule and mapping resources versioned and marked as engineering seeds unless empirical support is documented.
- Add focused tests for changed behaviour, especially provider errors, offsets, literal controls, negation, quotation, and unsupported languages.
- Do not add telemetry, remote persistence, or external model calls by default.

## Data and language contributions

Only synthetic fixtures are accepted during Stage 0. Mark them `source_type: synthetic_example`, use `consent_tier: public_example`, document the generation/review protocol, and choose an explicit data license. Avoid examples that resemble a real person or event.

A phrase-to-domain proposal must include literal controls, counterexamples, language variety, provenance, uncertainty, and a reviewer competent in that variety. A phrase is never evidence for a universal property of its speakers.

## Pull requests

Explain the problem, scientific or engineering assumption, validation performed, data/licensing impact, and known limitations. Passing automation is necessary but does not establish scientific validity.

By intentionally submitting code or documentation for inclusion, you agree that it may be distributed under Apache-2.0. Data contributions require their own explicit license and review.
