# Annotation guidelines v0.1

## Purpose

Annotate text-supported bodily and physical imagery while preserving ambiguity, literal readings,
and disagreement. Evidence annotation supports later emotion hypotheses; it is not itself the
user-facing objective. Do not assign a single gold emotion, diagnosis, personality, physiology, or
speaker intent.

Direct emotion self-report is not metaphor evidence, but it is also not invalid input. Preserve it
as a separately typed speaker observation for the interaction layer instead of forcing it into a
metaphor span or discarding it as a negative example.

## Required workflow

1. Read the complete synthetic record and supplied context.
2. Decide whether a bodily or physical description is actually present.
3. Mark the smallest exact span that preserves the relevant expression.
4. Add only domains directly supported by that span.
5. Write a short literal gloss of the image.
6. Record uncertainty and competing readings rather than forcing consensus.
7. Abstain when the expression is literal, quoted, negated, third-person, unsupported, or dependent on undocumented cultural knowledge.

This abstention rule applies to **person-level metaphor mapping**, not to preservation of a direct
speaker statement or to evidence inspection. Later components may propose competing hypotheses,
but their labels must remain separate from the evidence annotation.

## Span rules

Offsets are zero-based and end-exclusive. Copy source characters exactly, including script and punctuation only when necessary. Do not silently translate, segment, correct spelling, or merge non-contiguous evidence. Create separate spans when different phrases support different domains.

## Literal and discourse controls

- “The metal box is heavy” is an object description and should not become a speaker-experience annotation.
- “I am not weighed down” must preserve negation; the positive phrase alone is not evidence.
- “She said ‘my chest is burning’” is attributed to another speaker unless the record explicitly scopes the quotation otherwise.
- Medical descriptions may be bodily evidence but must not be interpreted diagnostically.

## Cultural and language boundaries

Record the language variety only when documented. Familiarity with an idiom is not evidence that all speakers share one interpretation. A culturally specific proposal requires provenance, counterexamples, competent review, and documented disagreement. Annotators may mark “insufficient knowledge” without penalty.

## Confidence

Confidence measures how clearly the text supports the annotation:

- `0.80–1.00`: direct, unambiguous textual support;
- `0.50–0.79`: plausible support with meaningful alternatives;
- `0.24–0.49`: weak support retained for review; and
- below `0.24`: omit the feature or abstain in the reference baseline.

These bands are engineering guidance and are not empirically calibrated.

## Disagreement

Retain each independent annotation before discussion. Record differences in span boundaries, domains, glosses, and abstention. Adjudication may produce a benchmark target but must not erase the original disagreement from research releases.

## Safety and privacy

Stage 0 accepts synthetic text only. Do not annotate or submit real personal narratives, precise places, dates, contact details, diagnoses, or third-party information. Follow `DATA_GOVERNANCE.md` if such content is encountered accidentally.
