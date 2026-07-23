# Model baseline decision v0.2

## Historical status

This document preserves the v0.2 experiment decision and is superseded for current release policy
by the v0.3.1 protocol and results. References below to the 4B model as a `baseline` or historical
default mean only the control role inside that model matrix. For v0.1.0a0, required regression
coverage comes from deterministic fixtures and mocked provider responses; Qwen 3 4B is an optional
small-model stress probe, not a project reference model or release dependency.

## Decision

Keep `interogen-qwen3:4b-q4` as the reproducible latency baseline. Do not promote a new
foundation model until the same cases, prompt, gate, decoding settings, and human rubric have
been compared.

Evaluate these models in order:

1. `qwen3.5:9b` as the primary challenger;
2. `qwen3:14b` as a capacity control;
3. an optional cross-family model only after the first comparison is stable.

The executable comparison contract is `evaluation/model-comparison-v0.2.json`.

Generate or execute the frozen run matrix with:

```bash
PYTHONPATH=src .venv/bin/python evaluation/run_model_matrix.py \
  --cases evaluation/manual/local-model-cases-v0.1.jsonl \
  --output-dir evaluation/manual/raw/model-matrix-v0.2 \
  --dry-run
```

Remove `--dry-run` only after the required Ollama models are locally available. Use `--role
primary_challenger` to run Qwen 3.5 9B alone before downloading the capacity control.

## Why not replace the baseline immediately

The first local exploratory pilot exposed scope errors, inconsistent alternative triggering, and weak
evidence-feature mappings. A larger model may improve extraction, but it cannot decide whether
quoted, fictional, product, political, or third-person language should enter person-level
mapping. That responsibility now belongs to the versioned input gate.

The current 4B run therefore remains useful as a historical control. It is not considered a
validated scientific model.

## Candidate rationale

`qwen3.5:9b` is the first challenger because it is a current, compact multilingual model with an
official Ollama package and an Apache-2.0 upstream model. It should fit comfortably on the
existing 64 GiB Windows host. `qwen3:14b` is retained as a larger same-family control to test
whether failures are primarily capacity-related.

Upstream references:

- https://huggingface.co/Qwen/Qwen3.5-9B
- https://huggingface.co/docs/transformers/en/model_doc/qwen3_5
- https://registry.ollama.com/library/qwen3.5
- https://huggingface.co/Qwen/Qwen3-14B
- https://ollama.com/library/qwen3:14b

## Controlled comparison

Use one frozen case file and run each model three times with temperature zero. Preserve raw
responses, validated JSON, latency, model identifier, prompt hash, and gate version. Score:

- request and JSON-schema success;
- exact evidence spans and unsupported features;
- alternative-reading trigger precision and recall;
- human-rated usefulness and overreach;
- abstention on literal and out-of-scope controls; and
- median latency and peak host memory.

Do not compare old and new models using different prompts. Prompt changes require a separate
factorial comparison.

## Promotion rule

A challenger may become the default only if it introduces no new boundary failure, reaches at
least 99% valid structured outputs, does not regress exact evidence selection, and improves the
weak alternative-reading recall observed in the pilot. Human review remains mandatory because
the current private sample is too small for an automatic promotion decision.

## Current execution status

`qwen3.5:9b` is installed on the Windows development host and passed one end-to-end structured
smoke test through the SSH tunnel. The response preserved the exact primary evidence and passed
the input gate, but omitted an explicitly suggested competing reading. The outcome supports
running the benchmark; it does not support replacing the 4B baseline.

The frozen 17-case boundary suite was subsequently run three times per model:

All figures in this table are synthetic engineering boundary-regression results only. They do not
measure scientific, physiological, clinical, cultural, or emotion-recognition validity.

| Model | Mean machine passes | Final structured results | Cross-repeat identical cases |
| --- | ---: | ---: | ---: |
| `interogen-qwen3:4b-q4` | 5.67 / 17 | 48 / 51 | 16 / 17 |
| `qwen3.5:9b` | 8.00 / 17 | 50 / 51 | 7 / 17 |

Qwen 3.5 9B improves aggregate boundary checks, generates more competing readings, and has fewer
final structured failures. It also varies substantially more across nominally identical runs and
does not reach the 99% structured-output promotion threshold. The 4B model remains the historical
default baseline; 9B remains the preferred experimental challenger.

Both models frequently miss required metaphor domains and mishandle negated or forbidden evidence.
Those shared failures should trigger a prompt/schema and benchmark-contract review before testing
the 14B capacity control. In particular, the v0.2 evidence schema cannot explicitly represent
negation polarity, so some apparent model failures may be task-definition failures.

That task-definition issue is addressed by schema v0.3, prompt v0.2, and mapper v0.2. The old
three-repeat results remain historical results under prompt v0.1 and must not be directly merged
with new runs. The replacement executable contract is `evaluation/model-comparison-v0.3.json`,
using `evaluation/manual/local-model-cases-v0.2.jsonl`. It reruns both Qwen models before adding
Gemma 3 12B as a cross-family control.

The aggregate private report is generated at
`evaluation/manual/raw/model-matrix-v0.2/matrix-summary.json`. This path is excluded from Git.
The completed runs predate per-attempt metadata, so first-attempt success must remain unknown even
though terminal logs showed retries. Future runs persist attempt counts and errors.
