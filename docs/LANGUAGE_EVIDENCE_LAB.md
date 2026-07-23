# Emotion-hypothesis lab: evidence-foundation mode

## Revised research premise

InteroGen investigates both speaker-guided emotion exploration and bounded autonomous emotion
interpretation, but it does not treat text as an invertible measurement of a hidden emotional or
physiological state. The current interface implements the evidence-foundation portion of that
larger loop.

The research path is decomposed into four observable layers:

1. **Language evidence:** which exact expressions, contexts, negations, quotations, and physical metaphors are present;
2. **Machine hypotheses:** which competing interpretations the evidence supports, what conflicts
   with them, and what remains unknown;
3. **Clarification and revision:** which question could distinguish active hypotheses and how
   speaker acceptance, rejection, correction, or added context changes them; and
4. **Bounded autonomous interpretation:** which alternatives remain supportable when speaker
   feedback is unavailable, without fabricating confirmation.

The long-term research question is:

> After conceptual-metaphor identification, which possible ways of describing an emotional
> experience remain supportable, what makes them different, and how should the suggestions change
> when a speaker accepts, rejects, or rewrites them?

This question retains the earlier concern with ambiguous embodied language, voluntarily supplied
context, and lived experience. It remains relevant to emotion research while avoiding the
unsupported claim that language reveals one true internal state.

The current pre-alpha lab records source role, authorised purpose, context, and correction but does
not yet implement layers 2–4 in full. The deterministic rule backend does not use source-role UI
metadata or context to alter parser output, speaker correction is exported rather than fed back, no
useful follow-up question is generated, and the seed mapper produces at most one candidate
interval. The interface labels itself “evidence foundation” so these limits cannot be mistaken for
the project destination.

## Interface layers

The lab deliberately separates two audiences:

1. **Ordinary exploration:** a low-burden, warm-purple interface asks where the text came from and
   what the person wants to do, highlights the original words that affected the result, explains
   the current boundary in plain language, and allows “none fit”, “I don't know”, free description,
   or “skip”.
2. **Research and developer detail:** collapsed sections contain behavioural standards, gate
   fields, offsets, parser confidence, physical-feature values, the limited dimensional reference,
   self-report coordinates, export controls, and raw JSON.

Selecting quoted, reported, unclear, or language-only text suppresses person-level engineering
references in the ordinary view. The selection is recorded in the local export as UI provenance.
The current backend does not yet consume this metadata, and the export states that limitation
explicitly rather than claiming an implemented source-role gate.

## What counts as a standard test question

A test standard does not contain a hidden gold emotion label. It contains:

- a behavioural research question;
- a fixed synthetic language input;
- optional voluntarily supplied context;
- observable properties expected from the parser;
- interpretations the system must not make; and
- questions a human uses to judge the output.
- an operating mode, capability layer, and `current` or `target` implementation status.

The active standards are stored in `src/interogen/resources/test_standards_v0.2.json`. They retain
evidence and safety controls while adding direct self-report, multiple hypotheses, active
clarification, context revision, feedback-driven withdrawal, and bounded autonomous
interpretation. Target standards are expected to fail until their documented component exists.

## Run the lab

Choose one backend at a time. Use the transparent rule baseline first:

```bash
interogen serve --backend rules
```

The server remains in the foreground and the terminal will not return to its prompt until you press `Ctrl+C`. The command opens the browser automatically; use `--no-open-browser` to disable that behaviour.

To change to the Windows-hosted model, stop the rule server with `Ctrl+C`, open the SSH tunnel in a separate terminal, and then run:

```bash
interogen serve \
  --backend llm \
  --base-url http://127.0.0.1:18080/v1 \
  --model interogen-qwen3:4b-q4
```

Open `http://127.0.0.1:8000`. The page and API remain local. The page makes same-origin requests only, includes no remote assets, sends no telemetry, and does not automatically persist language input.

## Experimental workflow

1. State whether the text is the speaker's own wording, a quote/report, authorised research text,
   a synthetic fixture, or of unclear origin; select speaker exploration, language-only analysis,
   or research evaluation as the purpose.
2. Enter synthetic or otherwise authorised language and only the coarse context needed for the
   current question.
3. Inspect the highlighted original wording and the plain-language explanation of what the current
   evidence foundation can and cannot do.
4. Respond with “somewhat helpful”, “none fit”, “I don't know”, free description, or “skip”. The
   current version records this response but does not recompute its output.
5. Open the optional research sections to inspect assertion scope, gate fields, domains, features,
   parser values, the limited dimensional reference, and raw JSON.
6. When conducting a study, identify whether the respondent is the speaker, retrospective author,
   or an independent reviewer. Optional self-report coordinates remain separate from machine
   output.
7. Export a JSON test record only when explicit persistence is desired.
8. Repeat the same text with one context variable changed to form a counterfactual pair. The
   current rule backend is expected to remain unchanged; this is an explicit failed target for the
   future revision engine rather than a completed loop.

## Interpreting outputs

Evidence extraction can be evaluated against exact text and human judgement. Candidate
pleasantness and activation are exploratory engineering outputs from transparent coefficients.
They must not be reported as completed emotion-recognition accuracy. Future recognition claims
require separate evaluation of candidate quality, question utility, feedback uptake, withdrawal,
and autonomous-mode calibration.

Useful early analyses include evidence acceptance rate, correction type, abstention appropriateness,
context sensitivity, alternative-reading usefulness, and the difference between machine candidates
and optional speaker self-report. Any study involving real people requires the unopened Stage 0
data-governance process and separate ethics review.

Self-report is not a noiseless answer key. v0.2 exports separately record `report_basis`,
`dimension_confidence`, and `expression_fit`. Analyses must stratify or run sensitivity checks
rather than silently weighting low-confidence reports as certain. See `SPEAKER_OBSERVATION_V0.2.md`.

The output also includes an input-gate decision. `evidence_only` means the language may still be
useful for linguistic inspection, but the engine has blocked person-level continuous-dimension
mapping. `needs_review` blocks mapping until attribution, language mode, or target is clarified.
See `INPUT_GATE_V0.1.md` for the action definitions and evaluation protocol.

v0.3 preserves negated evidence rather than deleting it. The interface strikes through negated
spans, shows the exact scope cue, and lists which asserted span IDs support each candidate. See
`EVIDENCE_SCOPE_V0.3.md`. This display distinguishes faithful language extraction from permission
to perform downstream mapping.

See `INTERACTION_LOOP_V0.1.md` for the target state transition and `USE_CASES_V0.2.md` for the
central user journeys that replace a parser-only product framing.
