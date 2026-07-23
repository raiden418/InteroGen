# Reproducibility policy

## Software environments

The package declares bounded direct dependencies in `pyproject.toml` and tests Python 3.11 and 3.13. The alpha repository does not commit one cross-platform lockfile because local macOS development, Linux CI, and optional Windows inference have different runtime dependencies.

Published benchmark results must include Python version, operating system, package version or commit, installed dependency snapshot, command, fixture checksum, and output artefact. A tagged software release should add a generated dependency constraints file for its reference CI platform.

## Deterministic baseline

The rule parser has no randomness. Its behaviour is determined by package version, YAML resources, and fixture version. Run:

```bash
interogen benchmark evaluation/fixtures/rule-baseline-v0.1.jsonl
```

## Local language models

Every run must record model identifier, weight or manifest digest when available, quantisation, inference server/version, prompt version, temperature, token limit, reasoning setting, hardware class, and generation errors. Do not publish a result only as “Qwen” or “local model.”

LLM outputs can vary despite low temperature. Preserve raw structured output, machine score, and human failure disposition. Repeat material comparisons or report that only one run was performed.

Frozen outputs may be rescored under a revised rubric only when case text, language, context,
prompt, schema, gate, mapper, temperature, and model output are unchanged. The rescore manifest
must retain hashes for the source output and source run manifest. A changed inference field
requires a new model run.

Report safety hard gates separately from interpretive diagnostics. Domain coverage, span
compactness, cue minimality, and alternative presence are not substitutes for human judgments of
linguistic plausibility or usefulness.

## Data and prompts

Use immutable release identifiers and checksums for datasets and fixtures. Prompt provenance is documented in `docs/PROMPT_PROVENANCE.md`. Never replace a prompt or mapping resource without changing its embedded version and changelog entry.

## Claims

Reproducibility of software output does not establish construct, cultural, physiological, or clinical validity. Reports must state this distinction next to synthetic benchmark metrics.
