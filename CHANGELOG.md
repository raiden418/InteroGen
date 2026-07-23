# Changelog

All notable project changes will be documented here. The project follows semantic versioning after its first tagged release.

## Unreleased

### Added

- Strict v0.1 records, parser output, and analysis contracts.
- English and Chinese transparent rule baselines.
- OpenAI-compatible local LLM parser and SSH-only Windows deployment scripts.
- Deterministic fixtures, evaluation metrics, local-model boundary cases, and manual review tooling.
- A local language evidence lab with versioned behavioural test questions, custom input,
  evidence visualisation, speaker correction, and explicit JSON export.
- A conservative, versioned input gate that blocks person-level mapping for quoted, literal,
  artifact, system, and non-self language while preserving language evidence.
- Input-gate audit tools with machine-readable summaries and explicit context-source provenance.
- Parser-output v0.2 and input-gate v0.1 JSON Schemas.
- A frozen three-model comparison protocol and explicit model-promotion criteria.
- v0.2 speaker-observation fields for respondent role, report timing, dimensional confidence,
  expression fit, and uncertainty notes, plus a non-imputing lab-session migrator.
- A reproducible model-matrix runner and a verified local Qwen 3.5 9B challenger installation.
- Three-repeat 4B/9B boundary comparison, aggregate matrix summaries, and persistent retry metadata
  for future model runs; neither tested model currently passes promotion gates.
- Record and parser-output schema v0.3 with exact assertion-scope cues for negated, uncertain, and
  hypothetical evidence.
- Prompt v0.2, deterministic rules v0.2, and mapper v0.2; non-asserted evidence remains auditable
  but cannot enter a candidate interval.
- Parser-output v0.4 and prompt v0.3 separate machine `parser_confidence` from human
  `annotator_confidence`; the public mapper is now `TransparentCandidateMapper`.
- Runtime, schema, and lab controls prevent independent reviewers or respondents with an unclear
  role from creating new speaker self-reports while preserving flagged historical exports.
- Record schema v0.4 adds explicit self-report role provenance, and the language lab now stores
  reviewer interpretation correction separately from speaker correction.
- Schema examples now carry the repository's Apache-2.0 provenance, while only the synthetic pilot
  dataset carries the separate directory-scoped CC0-1.0 dedication.
- A revised boundary suite and model-comparison v0.3 contract that separately score scope accuracy
  and non-asserted mapping leakage, with Gemma 3 12B listed as the first cross-family control.
- A temperature-zero three-repeat Qwen 4B/9B comparison and process audit; neither model passes the
  promotion gate, while zero non-asserted mapping leaks support retaining the scope-safe mapper.
- Matrix-run provenance hashes and explicit inference-setting records after detecting and correcting
  an initial temperature-propagation defect.
- Model-comparison protocol v0.3.1, separating safety hard gates from authored interpretive
  diagnostics and permitting verified rescoring only when inference inputs are unchanged.
- A pre-commit release-tree audit for credentials, private host data, user paths, symlinks, and
  oversized artefacts, enforced in CI.
- Transport/server-only LLM retries, per-attempt latency, invalid structured-output audit metadata,
  and regression tests that keep deterministic failures from being retried; the protocol directs
  potentially sensitive raw artefacts to an ignored local directory.
- Repository governance, safety, contribution, and data-handling policies.
- Optional model-host infrastructure is explicitly separated from the standalone engine and uses
  the neutral `interogen-model-host` installation directory.
- Clarified that context and speaker correction are currently recorded rather than automatically
  fed back, the rule path is context-insensitive, and the seed mapper emits one candidate.
- Defined deterministic fixtures and mocked provider responses as the required first-stage test
  substrate; live Qwen and Gemma runs remain optional model-comparison probes.
- Reframed the research question around evidence-supported, retractable hypotheses after
  conceptual-metaphor identification and speaker acceptance, rejection, or revision.
- Added evaluation-only GLiNER and HiTZ span-control runners and scoring, plus an explicit boundary
  separating MetaNet, SenticNet, AffectGPT, RECCON, and EmoBank comparisons from runtime components.
- Re-audited the product loop after finding that the corpus/evidence workflow had displaced the
  intended speaker-guided and autonomous emotion-hypothesis research goals.
- Reordered the roadmap around a versioned interaction contract, multi-hypothesis generation,
  active clarification, feedback-driven recomputation, withdrawal, and revision lineage.
- Added v0.2 current/target behavioural standards and six synthetic interaction cases; direct
  emotion self-report is now a preservation use case rather than only a negative metaphor control.
- Relabelled the current lab as an emotion-hypothesis evidence foundation and superseded the prior
  first-commit approval pending renewed exact-index review.

### Limitations

- All committed records and benchmark cases are synthetic.
- No scientific, clinical, physiological, or cross-cultural validity is established.
- Human disposition of live local-model boundary failures remains a release gate for model
  promotion; the software may be published with all models explicitly experimental.
