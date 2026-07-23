# Evidence assertion scope v0.3

## Why this version exists

Earlier boundary tests treated a negated expression such as “not heavy anymore” as evidence that
must disappear. That conflated two different questions:

1. **Was the image present in the language?** Yes: `heavy` is an auditable source span.
2. **Was the image asserted as current?** No: `not` places it under negation.

Deleting the span makes extraction less faithful and prevents evaluation of negation handling.
Mapping it as current makes the downstream candidate wrong. v0.3 therefore preserves linguistic
evidence and records whether it is asserted.

## Contract

Every v0.3 evidence span has:

- `assertion_status`: `asserted`, `negated`, `uncertain`, `hypothetical`, or `unclear`;
- `scope_cues`: exact source slices that establish negation, uncertainty, hypothetical scope, or
  relevant temporal qualification.

`negated`, `uncertain`, and `hypothetical` spans require a matching cue type. Cue offsets are
zero-based and end-exclusive and are validated against the original text. `unclear` is reserved
for genuine scope ambiguity; it is not a substitute for omitting analysis.

## Mapping rule

The reference mapper consumes a physical feature only when **all** evidence spans linked to that
feature are `asserted`. This conservative all-linked rule prevents a feature that combines asserted
and negated evidence from leaking into a candidate interval.

Non-asserted spans remain visible in parser output, review exports, and evaluation. They are not
silently discarded and do not become self-report.

## Version compatibility

- v0.1 and v0.2 records remain valid historical inputs and are interpreted as `asserted` when scope
  fields are absent.
- A record may explicitly store `assertion_status` or `scope_cues` only with
  `schema_version: "0.3"`.
- Parser output v0.3 serializes the new fields for every evidence span.
- Historical model runs retain their original prompt, mapper, and schema versions and must not be
  rescored as if they had emitted v0.3 scope annotations.

## Evaluation

The v0.2 boundary cases and v0.3 model-comparison contract separately score:

- exact evidence extraction;
- exact scope-cue offsets;
- assertion-status accuracy; and
- leakage of non-asserted evidence into mapped candidates.

This is a linguistic scope test, not evidence that the system has recovered a person's actual
experience.
