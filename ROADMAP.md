# InteroGen Open Research Roadmap

This roadmap makes the project useful before it makes it ambitious. Each stage has a public artefact and a release gate. A later stage does not begin merely because a demo is attractive; it begins when the prior gate is satisfied.

## North-star outcome

Create a trustworthy interactive research engine that helps people and researchers explore several
evidence-linked ways of describing an emotional experience. It should show what each suggestion is
based on and what remains unknown, let a speaker reject, refine, or replace any suggestion, and
record how and why the suggestions change. When no speaker is available, it may offer a clearly
bounded autonomous interpretation that keeps alternatives and uncertainty visible.

The north-star outcome is **not** an automated claim about a person's true emotion or physiology.

## Stage 0 — Charter and safety foundation

**Deliverables**

- Repository charter, scope, non-goals, and prohibited uses.
- Threat model covering sensitive disclosures, re-identification, cultural stereotyping, prompt injection, and unsafe mental-health interactions.
- Code of conduct, contributor agreement, data-governance policy, deletion policy, and incident-response contact.
- Version 0.1 of the JSON Schema and data dictionary.
- A research advisory group that includes affective science, linguistics, privacy/HCI, and at least one representative for each initial language community.

**Gate**

- No personal data accepted until the governance documents, review roles, and deletion procedure are publicly testable.
- No unsupported diagnostic, physiological, or therapeutic claim remains in user-facing documentation.

## Stage 1 — Closed-loop contract and synthetic interaction cases

**Deliverables**

- A versioned interaction contract for competing hypotheses, unknown conditions, clarification
  questions, speaker responses, revision actions, and hypothesis lineage.
- Synthetic English/Chinese cases covering direct emotion self-report, embodied ambiguity,
  conflicting cues, context revision, candidate rejection, and autonomous interpretation.
- Behavioural standards that mark what the current evidence foundation can perform and what remains
  a target capability.
- An annotation manual for evidence and an interaction-review manual for judging whether a
  question distinguishes candidates and whether feedback was actually applied.

**Gate**

- Every suggestion must show its textual evidence, what remains unknown, and at least one plausible
  alternative where the evidence permits one. A speaker must be able to reject, refine, or replace
  it without the system quietly restoring the same suggestion under another identifier.
- A direct self-report such as “I am sad” must be preserved as a speaker statement rather than
  rejected merely because it is not a metaphor.
- Synthetic feedback tests must show that rejection cannot leave the rejected hypothesis active
  under a new identifier.
- No real participant data is required or accepted for this gate.

## Stage 2 — Evidence and multi-hypothesis baselines

**Deliverables**

- Deterministic evidence baseline and transparent structured-output model baseline.
- Independent evidence-only controls for multilingual open-label span discovery and English
  metaphor-token discovery; control outputs cannot enter person-level mapping.
- A hypothesis-set generator that produces zero or more genuinely distinct candidates rather than
  one interval plus prose alternatives.
- Tasks separated by validity: evidence extraction, metaphor-domain classification, hypothesis
  generation, direct-self-report preservation, uncertainty estimation, and abstention. Self-report
  is used for feedback analysis, not as an unqualified prediction target.
- Versioned prompts, model identifiers, inference settings, seeds, cost estimates, and test fixtures.
- Evaluation harness measuring span F1 where appropriate, candidate evidence support, hypothesis
  diversity without paraphrase inflation, calibration, selective risk/coverage, and errors by
  language variety and metaphor domain.
- A written component-promotion gate separating positioning comparisons, method references,
  evaluation-only controls, and default runtime dependencies.

**Gate**

- Every published result includes a baseline comparison and an error analysis.
- The system may only say "insufficient evidence" when its validation procedure supports abstention.
- No metric is presented as physiological or clinical validity.
- Evidence-only controls are not credited with completing emotion interpretation or feedback
  revision.

## Stage 3 — Active clarification and feedback-driven revision

**Deliverables**

- A local-first interface with two explicit modes: speaker-guided exploration and bounded
  autonomous interpretation.
- A question selector that asks only when an answer is expected to distinguish active candidates;
  it must also support “none of these” and free-form correction.
- A revision engine that consumes accepted, rejected, corrected, or contextual feedback and emits
  retained, revised, withdrawn, and new hypotheses with parent links and reasons.
- Visualisations showing evidence, alternatives, unanswered conditions, and hypothesis history
  without diagnosing users.
- Export/delete controls and a transparent data-flow diagram.
- Accessibility review for colour, motion, language clarity, and emotional safety.

**Gate**

- Synthetic end-to-end tests verify multiple candidates, a discriminating question, feedback
  uptake, correct withdrawal, and an auditable revision trace before any participant study.
- A later usability study verifies that users distinguish a model suggestion from a fact about
  themselves and experience the tool as reflective assistance rather than a form-filling task.
- All networked storage is opt-in and documented; local use works without transmitting narratives.
- Crisis-related text is handled with a safe, non-diagnostic response and links appropriate to the configured locale, not a generated assessment.

## Stage 4 — Governed participant study and community expansion

**Deliverables**

- A small, explicitly consented bilingual study focused on clarification usefulness, correction
  fidelity, perceived agency, and failure modes rather than emotion-classification accuracy alone.
- Language-community review process and paid or otherwise equitable recognition for expert annotation.
- Contribution templates for idioms, ideophones, metaphors, literal glosses, counterexamples, and provenance.
- Per-language dataset cards and fairness/error reports.
- Public decision log for contested mappings and removals.

**Gate**

- Each added language variety has named maintainers or an accountable review partner.
- Language-level claims remain descriptive of the corpus and never become rules about speakers.
- Data licensing and consent are verified record by record.
- Participant corrections remain primary observations and are never silently overwritten by model
  output or collapsed into a single adjudicated emotion label.

## Stage 5 — Optional multimodal research track

This stage is deliberately separate from the core project.

**Preconditions**

- Independent ethics review and a modality-specific consent process.
- Clear separation between signals, subjective self-reports, and machine outputs.
- Security review, retention limits, data-use agreement, and a prospective evaluation protocol.

**Possible deliverables**

- A prosody feature baseline that describes acoustic properties without asserting internal physiological truth.
- A multimodal benchmark with documented recording conditions and participant consent.

Wearables or biosignals do not enter the project without these preconditions.

## Longer-term target repository structure

This is an architectural target, not a claim about the v0.1.0a0 directory layout. The first source
release intentionally co-locates annotation guidance under `docs/`, baselines under `src/` and
`evaluation/`, and the local explorer under `src/interogen/resources/`.

```text
interogen/
  schemas/              # Versioned JSON Schema and examples
  annotation/           # Guidelines, tooling, adjudication notes
  datasets/             # Dataset cards and release manifests; no raw submissions
  baselines/            # Reproducible rule and model baselines
  evaluation/           # Metrics, splits, and error analysis
  explorer/             # Local-first interface
  governance/           # Policies, threat models, decision log
  docs/                 # Theory/evidence separation and tutorials
```

## First public release checklist

- [x] `LICENSE` for code and explicit licenses for every released non-code asset.
- [x] `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, and `DATA_GOVERNANCE.md`.
- [x] Record and parser-output schemas, data dictionary, synthetic examples, validator, and tests.
- [x] Versioned input gate, explicit context provenance, and auditable routing report.
- [x] Fallible-speaker-observation fields, v0.1 migration, and uncertainty-aware lab export.
- [x] Assertion-scope v0.3 contract that preserves negated evidence and blocks it from mapping.
- [x] Synthetic dataset card and reference baseline model card.
- [x] Deterministic and structured-output baselines with abstention paths.
- [x] Reproducible benchmark command and explicit synthetic-fixture limitations.
- [x] Threat model and documented deletion, correction, and incident routes.
- [x] Closed-loop positioning audit, component boundary, v0.2 behavioural standards, and synthetic
  interaction-use-case specification. These define targets; they do not claim the loop is built.
- [x] Run Qwen 3 4B and Qwen 3.5 9B three times under the frozen v0.3 scope protocol.
- [x] Freeze v0.3.1 hard gates and diagnostics, then rescore unchanged Qwen outputs with source hashes.
- [ ] Complete the Gemma 3 12B cross-family control under v0.3.1.
- [ ] Human-review every live-model boundary failure before promoting any model.
- [x] Scan the pre-Git release candidate tree for secrets, private hosts, paths, symlinks, and large files.
- [x] Refresh the staged index after the product-loop revision, then repeat the privacy, secret,
  and full-diff review against that exact index before commit.
- [ ] Restore green GitHub Actions runs for Python 3.11 and 3.13 after the first-push test-path
  failure is corrected.
- [ ] At the public-visibility transition, enable private vulnerability reporting and protect
  `main` with the passing Python and package-build checks required.
- [ ] Enable secret scanning and decide whether CodeQL code scanning is required for the first
  public release; record any accepted omission explicitly.

The unchecked Gemma and human model-review items block **model promotion**, not the first pre-alpha
source commit. The exact staged-index review and private first source commit are complete. Public
release remains blocked by the failed first-push CI run and the GitHub controls above.

The required first-stage test substrate is the deterministic rule fixture plus mocked provider
responses. No live small language model is required for CI or the first source commit. Qwen 3 4B
is retained only as an optional low-cost boundary probe; Gemma is required only before a
cross-family comparison or model-promotion claim.

The first source commit may publish an explicitly incomplete evidence foundation. It must not
describe the current lab as a completed emotion-recognition loop. Multi-hypothesis generation,
active clarification, feedback-driven recomputation, and revision lineage remain post-commit core
implementation gates.

## Decision rules

- Prefer a smaller, consented, multilingual corpus over a larger, weakly sourced scrape.
- Prefer a transparent baseline over an impressive model without evidence traces.
- Prefer multiple distinguishable hypotheses over one score accompanied by decorative alternatives.
- Ask a question only when its possible answers change the active hypothesis set.
- Prefer abstention over confident interpretation of ambiguous or culturally underrepresented text.
- Treat user correction as the primary revision signal; record whether each candidate was retained,
  revised, or withdrawn, and never overwrite correction with a model prediction.
- Publish negative findings and failure cases alongside successes.
