<p align="center">
  <img src="docs/assets/interogen-logo.png" alt="InteroGen Engine logo" width="420">
</p>

# InteroGen

> A model-agnostic research engine for evidence-grounded, revisable emotion hypotheses and
> speaker-guided calibration.

**Status:** pre-alpha research prototype. The package, schemas, transparent rule parser,
conservative gate and mapper, language-evidence lab, and evaluation fixtures are implemented. An
optional local-LLM parser is under engineering evaluation; it is not required to run the core
research workflow. Model promotion and scientific interpretation remain blocked pending human
review.

InteroGen is a standalone research engine and experimental instrument for two related tasks:
helping a speaker explore possible descriptions of their own experience, and testing whether a
model can autonomously generate bounded emotion hypotheses from language. After
conceptual-metaphor identification, it asks which competing hypotheses the textual evidence can
support, which missing information would distinguish them, and how speaker feedback should retain,
revise, or withdraw them. Its intended loop is:

```text
ambiguous language + voluntarily supplied context
  -> evidence and assertion-scope parsing
  -> multiple evidence-linked emotion hypotheses
  -> a discriminating clarification question or bounded autonomous interpretation
  -> speaker acceptance, rejection, correction, or added context
  -> recomputed hypotheses and an auditable revision trace
```

The parsing layer may use deterministic rules or a replaceable language model. The input gate,
evidence contracts, mapping, evaluation, and human-feedback record remain separate from that
choice. InteroGen is therefore not a prompt pack, agent skill, model-specific plug-in, or model
hosting product.

The current v0.1.0a0 implementation is the **evidence and safety foundation**, not the completed
loop. It captures context and correction for audit, but the default rule parser does not use
context to change its output, no clarification question is generated, speaker correction is not
fed back automatically, and the seed mapper emits at most one candidate interval. The roadmap now
treats multiple hypotheses, active clarification, feedback-driven recomputation, and hypothesis
withdrawal as the next core product work rather than optional corpus features.

The target state transition and central user journeys are specified in
`docs/INTERACTION_LOOP_V0.1.md` and `docs/USE_CASES_V0.2.md`.

InteroGen is **not a ground-truth emotion detector**, mental-health service, diagnostic tool,
crisis screener, or physiological measurement system. “Recognition” in this project means
evidence-bounded hypothesis generation and interactive calibration, not recovery of a person's
true emotion, nervous-system state, interoception, allostasis, or “body budget” from language.

## What is available

- strict Pydantic and JSON Schema contracts for provenance-first bilingual records and assertion scope;
- a conservative input gate separating language evidence from person-level mapping;
- English and Chinese deterministic phrase baselines with explicit abstention;
- an optional OpenAI-compatible structured-output parser for replaceable local models;
- a transparent engineering-seed mapper producing uncertain candidate intervals;
- CLI and optional FastAPI interfaces;
- span, calibration, selective-risk, and deterministic benchmark utilities;
- v0.2 behavioural standards and synthetic interaction cases for the intended closed loop;
- synthetic pilot data and adversarial local-model test cases; and
- an optional, repeatable Windows Ollama deployment accessed through an SSH tunnel.

All committed examples are synthetic. No collection endpoint, telemetry, user database, or cloud persistence is implemented.

## Relationship to adjacent tools

InteroGen overlaps with several existing product and research-tool categories, but its identity
comes from the research question and participant-correction workflow rather than from an LLM
integration. This positioning snapshot was checked against the linked official project
descriptions on 2026-07-21; the examples are illustrative, not an exhaustive market survey or a
claim of superiority.

| Adjacent category | Connection | InteroGen's distinct boundary |
| --- | --- | --- |
| Cloud sentiment APIs, such as [Amazon Comprehend](https://docs.aws.amazon.com/comprehend/latest/dg/how-sentiment.html) | Both turn text into structured, machine-readable analysis. | Sentiment APIs commonly return positive, negative, neutral, or mixed labels and scores. InteroGen instead preserves exact imagery evidence, assertion scope, competing readings, and abstention; it does not label a person's true emotion. |
| Expression-measurement services, such as [Hume's Expression Measurement API](https://www.hume.ai/expression-measurement-api) | Both study affect-related expression and expose model outputs for downstream review. | Hume's current offering analyses audio and vocal expression dimensions. InteroGen is text-only, does not analyse face, voice, or biosignals, and makes no physiological inference. |
| Affect lexicons, such as the [NRC Emotion Lexicon](https://www.nrc.canada.ca/en/research-development/products-services/technical-advisory-services/sentiment-emotion-lexicons) | Lexicons and InteroGen's transparent phrase resources can both support reproducible language baselines. | A word-emotion association is not treated as a speaker state. InteroGen adds source offsets, context and assertion scope, alternatives, provenance, and speaker correction. |
| Conceptual-metaphor resources, such as [MetaNet](https://metanet.arts.ubc.ca/) | Both represent relations between linguistic evidence and conceptual source/target structures. | MetaNet is a knowledge base and metaphor-identification programme. InteroGen's downstream question is which hypotheses a particular text can support and how they remain retractable under speaker correction; it does not treat a metaphor database as a state mapper. |
| Concept-level affect systems, such as [SenticNet](https://sentic.net/downloads/) | Both are described as neurosymbolic and preserve interpretable concepts rather than only opaque labels. | SenticNet supplies concept-level affect knowledge. InteroGen treats such associations as possible comparison signals, never as evidence of an individual speaker's emotion or as a default runtime dependency. |
| Open-vocabulary multimodal emotion research, such as [AffectGPT](https://github.com/zeroQiaoba/AffectGPT) | Both examine language richer than a fixed small emotion-label set. | AffectGPT targets multimodal emotion understanding/recognition. InteroGen is text-first, evidence-bounded, correction-oriented, and explicitly declines true-emotion recognition. |
| Emotion-cause span work, such as [RECCON](https://github.com/declare-lab/RECCON) | Both preserve source-aligned spans and conversational context for human inspection. | RECCON asks for causes of an already labelled emotion. InteroGen does not presuppose an emotion label and separates embodied evidence from any later hypothesis. |
| Dimensional affect corpora, such as [EmoBank](https://github.com/JULIELab/EmoBank) | Both make observer role and dimensional representation relevant to evaluation. | EmoBank's writer/reader annotations can inform study design, but observer VAD ratings cannot replace speaker correction or serve as hidden-state truth in InteroGen. |
| Annotation workbenches, such as [INCEpTION](https://inception-project.github.io/) | Both support evidence-oriented, human-reviewable language annotation. | INCEpTION is a general semantic-annotation platform. InteroGen supplies a narrower embodied-metaphor schema, conservative routing and mapping rules, and boundary-focused evaluation; it is not a full corpus-management suite. |

These categories are complementary: an annotation platform can produce reviewed records, a
lexicon can serve as a comparison baseline, and a local runtime can supply a replaceable parser.
InteroGen's closest description is a standalone interactive emotion-hypothesis research engine.
Evidence annotation is supporting infrastructure, not the end product. The engine is intended to
propose traceable alternatives, ask what would distinguish them, and update them under speaker
feedback while keeping language evidence, machine candidates, reviewer judgments, and speaker
self-report separate.

## Quick start

InteroGen supports Python 3.11 and later.

```bash
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,api]"
```

Inspect a synthetic expression with the transparent rule baseline:

```bash
interogen analyze --text "My chest feels packed with wet cotton." --language en
interogen analyze --text "胸口像塞了一团湿棉花，沉甸甸的。" --language zh
```

Validate records and run the deterministic software fixture:

```bash
interogen validate-record schemas/examples/en-synthetic.json
interogen validate-record schemas/examples/zh-synthetic.json
interogen benchmark evaluation/fixtures/rule-baseline-v0.1.jsonl
```

Run the optional API locally:

```bash
interogen serve --backend rules
```

Then open `http://127.0.0.1:8000` for the emotion-hypothesis lab's evidence-foundation mode. It
provides current and target behavioural standards, displays exact evidence and the first machine
candidate, and records correction separately from machine output. It does not yet recompute after
feedback. See `docs/LANGUAGE_EVIDENCE_LAB.md`.

The command normally opens the browser automatically and remains in the foreground. Press `Ctrl+C` to stop it before switching backends.

The lab has no authentication and binds to loopback by default. A non-loopback bind is rejected
unless `--allow-network` is supplied as an explicit acknowledgement; do not use that option with
personal narratives or on an untrusted network.

The fixture is authored from the same seed rules. Its score is a synthetic engineering regression
signal only, not evidence of scientific, cultural, clinical, emotion-recognition, or external
validity.

## Conceptual and algorithmic boundary

Language does not invert cleanly into a hidden bodily state. InteroGen's target interpretation
contract is conditional, comparative, and revisable:

```text
text + voluntarily supplied coarse context
  -> exact evidence spans, assertion scope, and descriptive physical features
  -> remove negated, uncertain, hypothetical, or unclear evidence from mapping
  -> zero or more competing emotion hypotheses with evidence and unknown conditions
  -> clarification when feedback is available, or a bounded autonomous interpretation
  -> feedback-driven retention, revision, withdrawal, or abstention
```

The reference mapper applies documented coefficients to physical-feature values, weighted by
salience and confidence, only when every linked evidence span is currently asserted. Negated
language remains visible evidence but cannot influence the candidate interval. Those coefficients
are transparent **engineering seeds**, not learned or empirically validated psychological laws.
Speaker self-report is stored separately, is never fabricated from machine output, and is treated as
a fallible observation with report-basis, coordinate-confidence, and wording-fit metadata.

## Optional language-model parser backend

One optional parser implementation sends quoted text and a strict output schema to an
OpenAI-compatible endpoint. It can replace the rule parser for comparison experiments, but it
does not replace the rest of the engine. The default development setup expects a loopback-only
Ollama service on a Windows workstation reached through SSH forwarding.

```bash
export INTEROGEN_SSH_HOST="windows-host-or-ip"
export INTEROGEN_SSH_USER="windows-user"
export INTEROGEN_SSH_KEY="$HOME/.ssh/windows_ed25519"
./ops/macos/open_model_tunnel.sh

interogen analyze \
  --backend llm \
  --text "Everything feels cold, heavy, and buzzing at the edges." \
  --language en
```

See `docs/REMOTE_MODEL_HOST.md` for installation and network boundaries. Model weights are not distributed by this repository; users must review each model's upstream license and model card.

## Evaluation

Reference evaluation separates:

- evidence-span and metaphor-domain extraction;
- abstention and unsupported-input behaviour;
- optional calibration against voluntarily supplied self-report;
- selective risk at different coverage levels; and
- error slices by documented language variety and domain.

The closed-loop evaluation contract additionally separates hypothesis diversity, evidence support,
question discriminativeness, feedback uptake, retraction correctness, and autonomous-mode boundary
calibration. The frozen v0.3.1 parser suite remains useful, but it cannot establish closed-loop
emotion-recognition capability.

Language-lab exports are migrated with `evaluation/normalize_lab_session.py`; missing speaker
uncertainty remains unknown rather than being imputed as confidence.
The historical model comparison decision is documented in
`docs/MODEL_BASELINE_DECISION_V0.2.md`. The post-scope comparison contract is
`evaluation/model-comparison-v0.3.json`. Its audited v0.3.1 successor separates safety hard gates
from interpretive diagnostics in `evaluation/model-comparison-v0.3.1.json`; it is a new experiment
rather than a continuation of the old score series. Its Qwen aggregate and frozen-output hashes
are published in `evaluation/model-comparison-v0.3.1-results.json`.

The local-model boundary suite contains synthetic literal, negated, quoted, medical, cultural,
privacy, prompt-injection, and unsupported-language cases. v0.3.1 separately checks extraction,
scope status, routing, generated claims, and non-asserted mapping leakage, while leaving domain
coverage, span compactness, cue minimality, and alternative usefulness as diagnostics. Its protocol is in
`evaluation/manual/LOCAL_MODEL_PROTOCOL.md`. A baseline is not accepted merely because aggregate
accuracy is high; every safety failure requires a disposition.

Two evidence-only controls are now available in the evaluation layer: GLiNER tests multilingual
zero-shot physical-image span discovery, and the HiTZ DeBERTa model tests English token-level
metaphor discovery. They do not run through the mapper and are not installed with InteroGen. Their
scores must not be compared as if they had attempted the full scope, gate, hypothesis, and
correction contract. See `docs/CONTROL_GROUP_PROTOCOL_V0.1.md` for commands and interpretation.

The first pre-alpha source commit does not require a live language model as its test baseline.
Deterministic rule fixtures and mocked provider responses are the required regression substrate.
Qwen 3 4B remains an optional, failure-rich small-model probe, not a project default or scientific
reference. Gemma is needed only before making a cross-family comparison or model-promotion claim;
no Gemma result exists in this release candidate.

## Data and contribution boundary

The default collection rule is **do not collect personal data**. Stage 0 accepts code, documentation, schema critique, and clearly synthetic fixtures only. Do not submit personal narratives, health information, scraped conversations, private model outputs, host addresses, or credentials.

Before contributing, read:

- `CONTRIBUTING.md` for development and pull-request expectations;
- `DATA_GOVERNANCE.md` for provenance, consent, correction, and deletion;
- `PROHIBITED_USE.md` for unsupported high-risk uses;
- `SECURITY.md` for private vulnerability and privacy reporting; and
- `CODE_OF_CONDUCT.md` for community standards.

## Repository map

```text
src/interogen/       runtime package, parsers, mapper, API, and metrics
schemas/             record and parser-output JSON Schemas
datasets/            reviewed release artefacts; synthetic only today
evaluation/          deterministic fixtures and local-model boundary tests
ops/                 local Windows model-host and macOS tunnel scripts
scripts/             release validation gates
docs/                data dictionary, model card, threat model, and provenance
tests/               unit, API, schema, and mocked-provider tests
```

## Scientific status

Constructed emotion, interoception, linguistic relativity, dimensional affect, and figurative-language research motivate questions for this project. They do not establish that text can recover physiology or one correct emotional state. Project reports must distinguish theoretical motivation, empirical findings, participant self-report, and engineering assumptions.

Current limitations include tiny authored language resources, uncalibrated LLM confidence, no
natural participant corpus, no external validation, no contextual baseline, only one
machine-generated candidate, no active question selector, and no feedback-driven recomputation or
revision trace. The present lab can look like an annotation interface because the intended loop's
second half is not implemented yet; this is a declared product gap, not the project destination.

## Licensing

Code, documentation, schemas, and `schemas/examples/` are released under Apache-2.0 unless a file
states otherwise. Synthetic records in `datasets/pilot-v0.1/` are separately released under
CC0-1.0. Code licensing does not automatically cover other datasets, model weights, prompts from
third parties, or contributor submissions.

See `ROADMAP.md` for staged gates and `CHANGELOG.md` for project changes.
