# Input Gate v0.1

InteroGen must not treat every physical word or metaphor as sufficient evidence for mapping a
speaker-level candidate dimension. The input gate separates language-evidence analysis from the
stricter decision to run the candidate mapper.

## Actions

| Action | Evidence parser | Candidate mapper | Intended use |
| --- | --- | --- | --- |
| `analyze` | Run | Run if parser confidence also passes | Direct experiential embodied language |
| `evidence_only` | Run | Block | Quotations, literal physical statements, artifacts, systems, and non-self targets |
| `needs_review` | Run | Block | Ambiguous attribution, target, or language mode |
| `abstain` | Parser may still reject | Block | No relevant embodied-language signal |

The gate controls mapping eligibility, not whether a sentence is linguistically interesting.
Quoted fiction and political metaphor can remain useful language evidence while being blocked
from person-level candidate dimensions.

## v0.1 implementation

`TransparentInputGate` is a conservative multilingual symbolic baseline. It records:

- action;
- attribution;
- language mode;
- description target;
- context sufficiency;
- mapping eligibility;
- confidence and explicit reasons.

The engine attaches the decision to `parser_output.gate`. The mapper independently checks
`mapping_eligible`, so a caller cannot accidentally map an `evidence_only` result by going
through the standard engine path.

The rules are intentionally high precision and incomplete. `needs_review` is preferable to a
guess. Community-provided cultural rules must be versioned and tested rather than silently
added to a universal list.

## Relationship to an LLM gate

The symbolic gate is a safety boundary and regression baseline. A later LLM-assisted gate may
classify difficult attribution and literal/metaphorical distinctions, but it must not directly
override hard blocks. Recommended composition:

1. symbolic hard checks;
2. structured LLM gate for unresolved cases;
3. deterministic validation of the returned action;
4. parser execution;
5. mapper execution only when both gates allow it.

An LLM gate should use a separate, compact schema and report evidence for its decision. Using a
larger model is an optimization candidate, not a substitute for this boundary.

## Evaluation

Gate evaluation must use independent labels for:

- self, mixed, quoted, or unclear attribution;
- embodied metaphor, conventional metaphor, literal physical language, or non-embodied text;
- self, other person, artifact/system, fictional/quoted, general, or unclear target;
- mapping eligibility.

Measure per-class precision and recall and report the percentage sent to `needs_review`.
Negative controls must include literal body reports, medical descriptions, quotations, product
weight, economic contraction, fictional suffering, prompt injection, and unsupported cultural
metaphors.

## Current limitation

Input Gate v0.1 uses lexical signals and cannot resolve all discourse structure, irony, dropped
Chinese subjects, or nested quotation. It should be treated as an inspectable baseline. The next
version should be evaluated against independently reviewed synthetic controls or a future
consented pilot governed by the public data policy.
