# Parser and test-substrate model card v0.1

## Model details

InteroGen currently provides two replaceable text-only parser paths:

1. a required deterministic English/Chinese phrase-rule regression baseline; and
2. an optional structured-output adapter for an OpenAI-compatible local language model.

Neither path is a trained InteroGen model. The repository does not distribute model weights.

## Current-stage baseline policy

The first pre-alpha source commit uses deterministic fixtures and mocked provider responses as its
required test substrate. It does not require a live small language model. In the frozen v0.3.1
matrix, `baseline` is an experimental matrix role, not designation as the project's reference
model.

- Qwen 3 4B is retained as an optional low-cost, failure-rich boundary probe. It passed 7 of 17
  hard-gate cases per repeat, produced 45 of 51 structured results, and produced no alternatives.
- Qwen 3.5 9B is a same-family comparator, not a promoted default. It passed 10 of 17 hard-gate
  cases per repeat and produced nine alternative outputs, but only 42 of 51 structured results.
- Gemma 3 12B has no completed result in this release candidate. It remains an optional
  cross-family control needed only before a cross-family comparison or model-promotion claim.

Both completed Qwen probes had zero non-asserted mapping leaks and both failed promotion. Their
mixed trade-offs do not show that a larger model is uniformly better, and they do not justify
making either live model a project or CI dependency.

## Intended use

Use these parser paths to test schemas, evidence traces, abstention, evaluation tooling, and local
deployment as the first stage of an interactive emotion-hypothesis engine. They do not yet test
multi-hypothesis generation, active clarification, feedback recomputation, or revision lineage.

## Out-of-scope use

Do not use either parser path as a validated or ground-truth emotion detector, or for diagnosis,
crisis prediction, physiological inference, profiling, high-impact decisions, surveillance, or
claims about language communities. Research into evidence-bounded emotion hypotheses is intended;
operational claims that the current parser recognizes a person's actual emotion are not.

## Inputs and outputs

Input is text, broad language code, and optional voluntarily supplied coarse context. Parser output contains exact evidence spans, physical-feature descriptions, alternatives, uncertainty, abstention, backend provenance, and warnings. Candidate pleasantness/activation intervals are machine-generated engineering outputs and remain separate from speaker self-report.

JSON encoding keeps user text inside one request data field, and strict schemas reject malformed
provider structure. These controls do not establish the semantic safety or truth of generated
`alternative_readings`, `interpretation_note`, or `abstain_reason` text. Schema-valid model output
remains untrusted, may contain unsafe claims, and requires human review before use or sharing.

## Training data

The rule baseline has no training data. Its small YAML phrase inventories are manually authored engineering seeds. The local LLM's training data and limitations depend on the separately selected model and must be documented for each run.

## Evaluation

The committed six-case deterministic fixture is a software regression test derived from the same seed rules. Perfect fixture results do not establish generalisation. The seventeen-case local-model suite checks structure, offsets, literal controls, attribution, injection, privacy, unsupported language, and prohibited terms. Synthetic live-model aggregates are published as engineering audits; no tested model is promoted, and case-level human review remains incomplete.

The v0.2 behavioural standards and `evaluation/interaction-cases-v0.1.jsonl` add target tests for
direct self-report, multiple hypotheses, useful clarification, feedback revision, context
sensitivity, and autonomous interpretation. They are specifications, not completed model results.

## Limitations

- Rule matching is not robust discourse understanding.
- LLM confidence is self-reported and uncalibrated.
- English and Chinese examples are too small for language-level conclusions.
- The mapping coefficients are transparent but empirically unvalidated.
- Alternative textual readings do not yet produce genuinely separate probabilistic candidates.
- No component selects a discriminating question or applies a speaker response.
- No revision ledger records retained, withdrawn, revised, or superseded hypotheses.
- No clinical, physiological, longitudinal, demographic, or external validity exists.

## Environmental and operational notes

The rule baseline runs on CPU. Local LLM resource use depends on model and quantisation. Record model ID, quantisation, inference server, prompt version, settings, hardware class, and run date in every published result.
