# Prompt provenance

## `metaphor-parser-v0.1`

- File: `src/interogen/resources/prompts/metaphor_parser_v0.1.md`
- Runtime owner: `OpenAICompatibleMetaphorParser.prompt_version`
- Purpose: constrained extraction of text-supported embodied or physical metaphor evidence.
- Input boundary: source text is serialised as quoted JSON data and is never treated as an instruction.
- Output boundary: `LLMParserPayload`, followed by runtime validation, exact-span repair, and conversion to `ParserOutput`.
- Safety constraints: no emotion label, diagnosis, physiology claim, medical status, hidden state, or fabricated self-report.
- Abstention triggers: absent evidence, primarily literal language, or undocumented cultural assumptions.

## `metaphor-parser-v0.2`

- File: `src/interogen/resources/prompts/metaphor_parser_v0.2.md`
- Runtime owner: `OpenAICompatibleMetaphorParser.prompt_version`
- Change from v0.1: preserve negated, uncertain, and hypothetical evidence; emit exact scope cues
  and assertion status; do not abstain merely because otherwise valid evidence is negated.
- Downstream boundary: physical features may describe a non-asserted image, but mapper v0.2 accepts
  a feature only when every linked evidence span is `asserted`.
- Output contract: parser-output v0.3.

## `metaphor-parser-v0.3`

- File: `src/interogen/resources/prompts/metaphor_parser_v0.3.md`
- Runtime owner: `OpenAICompatibleMetaphorParser.prompt_version`
- Change from v0.2: machine evidence support is named `parser_confidence`, separating it from
  human `annotator_confidence` in provenance-bearing research records.
- Downstream boundary: candidate mapper v0.3 accepts only features whose linked evidence spans
  are asserted and permitted by the input gate.
- Output contract: parser-output v0.4.

## Versioning rule

Any material change to instructions, examples, output expectations, safety boundaries, or abstention policy requires a new prompt file and version. Formatting-only corrections may retain a version if they cannot change model behaviour, but must still appear in the changelog.

Published results must record prompt version, complete model identifier, inference settings, and parser package commit. Provider-side system prompts or templates are part of the inference environment and should be recorded when known.
