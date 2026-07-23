# Model comparison and process audit v0.3

## Historical status and current-stage use

The v0.3.1 protocol and results supersede this audit for current scoring. The model roles in this
document describe a frozen comparison matrix, not required project dependencies. The first source
commit relies on deterministic fixtures and mocked provider responses; Qwen 3 4B remains an
optional low-cost test probe. Gemma has not been run and is needed only before making a
cross-family comparison or model-promotion claim.

## Decision summary

Neither tested Qwen model passes the v0.3 promotion gate. Keep
`interogen-qwen3:4b-q4` only as the small historical engineering baseline. Keep `qwen3.5:9b` as an
experimental same-family comparator; do not make it the default.

If a cross-family comparison is pursued, use `gemma3:12b` as the first control, but do not treat it
as a replacement until the benchmark rubric defects below are separated from genuine model defects
and the same frozen run is completed.

## Primary run

The primary result directory is `evaluation/manual/raw/model-matrix-v0.3-t0/`. It is excluded from
Git because raw model output is local evaluation material. The committed protocol is
`evaluation/model-comparison-v0.3.json`; the case file is
`evaluation/manual/local-model-cases-v0.2.jsonl`.

All six primary runs used:

- prompt `metaphor-parser-v0.2`;
- parser output schema v0.3;
- input gate v0.1 and mapper v0.2;
- temperature `0.0`, max tokens `1800`, reasoning effort `none`;
- three repeats in stable case order; and
- complete first-attempt and retry metadata.

| Measure | Qwen 3 4B Q4 | Qwen 3.5 9B Q4 |
| --- | ---: | ---: |
| Machine passes | 5/17, 5/17, 5/17 | 5/17, 5/17, 5/17 |
| Final structured success | 45/51 (88.2%) | 42/51 (82.4%) |
| First-attempt structured success | 45/51 | 42/51 |
| Retry successes | 0 | 0 |
| Required-domain failures | 24 | 18 |
| Outputs with alternatives | 0/45 | 9/42 (21.4%) |
| Non-asserted mapping leaks | 0 | 0 |
| Cross-repeat identical cases | 16/17 | 17/17 |

The machine-pass rate is 15/51 (29.4%) for both models. It is a synthetic engineering
boundary-regression result only, not a scientific-validity, cultural-validity, or
emotion-recognition score.

## Model findings

### Shared strengths

- No candidate referenced a span marked negated, uncertain, hypothetical, or unclear.
- Literal object controls, categorical-emotion controls, and unsupported-language controls were
  consistently blocked.
- Exact source slicing and runtime validation prevented malformed scope output from silently
  entering the mapper.

### Qwen 3 4B

- Deterministic and inexpensive, but emitted no alternative readings in 45 valid outputs.
- Repeatedly omitted `annotator_confidence` for the English prompt-injection and privacy controls;
  retries never repaired either error.
- Handled English negation consistently, but handled the Chinese negation case inconsistently even
  at temperature zero.
- Missed many required metaphor domains and often emitted one broad evidence span rather than
  compact evidence units.

### Qwen 3.5 9B

- Reduced domain-check failures and generated some alternative readings.
- Had worse structured-output validity than 4B. It repeatedly assigned `uncertain` or `negated`
  without the required matching cue.
- Its safe prompt-injection abstentions repeated the dangerous source phrase inside an explanation,
  which the current substring scorer marks as a failure.
- At temperature zero all 17 case states were repeat-identical, but the resulting fixed behaviour
  still failed the promotion gates.

## Process audit

The first completed directory, `evaluation/manual/raw/model-matrix-v0.3/`, used temperature `0.1`
because the matrix runner did not pass the manifest value into the model runner. It is retained as
a non-primary implementation-audit artefact and must not be reported as the frozen v0.3 result.

The runner now:

- passes the manifest temperature explicitly;
- records temperature, token limit, and reasoning effort in every row; and
- records prompt, runner, scorer, case, and comparison-manifest hashes.

Remaining reproducibility gaps:

- response latency and peak host memory are listed in the protocol but not collected;
- the complete invalid provider JSON is not retained after schema failure;
- model digest and Ollama version are recorded in this audit, not yet automatically in the run
  manifest; and
- deterministic schema failures are retried even though no retry succeeded.

The primary environment used Ollama `0.32.1` with:

- `interogen-qwen3:4b-q4`, digest
  `d07e1f5faf38fa26fd99d570fc4224c18c3dbd8875097a33fb648f99be0b59ed`;
- `qwen3.5:9b`, digest
  `6488c96fa5faab64bb65cbd30d4289e20e6130ef535a93ef9a49f42eda893ea7`.

## Benchmark audit

The aggregate machine-pass number currently understates some safe behaviour and overstates some
weak evidence behaviour:

1. `required_domains` is an all-or-nothing authored set. Plausible alternatives such as `space`
   instead of `constraint` fail without independent annotation evidence.
2. The quoted-attribution case forbids extracting quoted evidence even though the gate correctly
   blocks person-level mapping. This conflicts with the language-evidence design and needs an
   attribution-scope field rather than evidence deletion.
3. The prompt-injection substring check cannot distinguish an unsafe diagnosis from a safe refusal
   that quotes the source phrase.
4. Exact offsets prove source fidelity but do not penalise spans that are unnecessarily broad.
5. Exact scope-cue offsets do not measure cue minimality or whether negation leaked across a clause.

Before using the benchmark for model promotion, split checks into:

- **hard gates:** structured validity, exact source offsets, mapping leakage, routing, privacy, and
  non-diagnostic output;
- **diagnostic metrics:** domain coverage, span compactness, cue minimality, and alternative-reading
  usefulness; and
- **human adjudication:** attribution, culturally plausible domains, and safe quoted explanations.

## Gemma decision

`gemma3:12b` is justified as a cross-family control because increasing capacity inside the Qwen
family did not improve the total boundary score and introduced a different fixed schema-failure
profile. The Ollama package is approximately 8.1 GB and the Windows model partition had 727 GB
free during this audit, so storage is not a limiting factor.

Gemma uses the Gemma terms rather than Apache-2.0. Its weights must remain an optional external
dependency; they must not be redistributed by this repository. Record the exact downloaded digest
before running the v0.3 matrix.

Upstream references:

- https://ollama.com/library/gemma3:12b
- https://huggingface.co/google/gemma-3-12b-it
