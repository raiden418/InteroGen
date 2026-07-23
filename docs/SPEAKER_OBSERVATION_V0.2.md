# Speaker observation and language uncertainty v0.2

## Premise

A speaker has privileged access to their own intended meaning, but neither introspection,
memory, dimensional rating, nor wording is error-free. InteroGen therefore treats self-report
as a participant-provided observation with documented conditions, not as latent-state ground
truth.

Three uncertainties remain separate:

1. **Expression uncertainty:** how closely the recorded sentence expressed the experience;
2. **Report uncertainty:** how confidently the speaker can place an approximate dimensional
   rating, especially after a delay;
3. **Model uncertainty:** how strongly text supports the parser and mapper output.

These values must never be merged into one confidence score.

## v0.2 fields

| Field | Meaning |
| --- | --- |
| `respondent_role` | Original speaker, retrospective author, independent reviewer, or unclear |
| `report_basis` | Concurrent, recent retrospective, distant retrospective, hypothetical, or unclear |
| `dimension_confidence` | Speaker's confidence in the approximate dimensional coordinates |
| `expression_fit` | Speaker's judgement of how closely the original wording matched the experience |
| `uncertainty_note` | Free-text reason for uncertainty without requiring sensitive disclosure |

An independent reviewer or a respondent with an unclear role may judge evidence and overreach but
cannot create speaker self-report. The current runtime, schema, and lab interface reject that
combination for new feedback. Historical exports remain auditable: normalization flags an invalid
combination instead of silently deleting or relabelling it.

Current standalone research records use record schema v0.4. They store the speaker role in
`self_report_provenance`, so a self-report does not lose its source identity when separated from a
lab feedback envelope. The lab also uses distinct inputs for reviewer interpretation correction
and speaker correction; neither field is copied into the other.

## Analysis rules

- Keep the original evidence parse independent: do not leak later self-report or correction into
  the first-pass parser and then score that parse as if it were blind.
- A future revision engine may consume explicitly authorised feedback as a separate,
  provenance-bearing input. It must record which fields changed the hypothesis set and must not
  rewrite the original evidence parse.
- Never replace missing uncertainty fields with `1`, a cohort mean, or a model prediction.
- Report correspondence to self-report descriptively and with its uncertainty; do not present it
  alone as ground-truth emotion-recognition accuracy.
- Publish results for all observations and separately by report basis, confidence, and
  expression-fit bands.
- Run sensitivity analyses with multiple documented thresholds; do not select a threshold after
  seeing which one improves the model.
- Split data by source and participant before creating repeated or counterfactual runs.
- Preserve disagreement between wording, model reading, and later self-report as research data.

The first pilot should not train on self-report. Its purpose is to test data quality, task
definition, clarification usefulness, and whether a revision engine faithfully applies an
authorised response without turning that response into a universal mapping.

## Migration

`evaluation/normalize_lab_session.py` converts v0.1 or v0.2 lab exports into canonical v0.2
JSONL. Legacy values are preserved, while missing role, basis, confidence, and expression fit
become explicit flags. Historical review data must not be retrospectively assigned high confidence
simply because an author is available later.
