# InteroGen product-loop re-audit — 2026-07-22

## Trigger

The maintainer determined that the evidence-and-correction framing had become too close to a
corpus annotation workflow and no longer made the original emotion-recognition research intuition
visible. This audit rechecks the roadmap, component plan, behavioural standards, and use cases
against the revised objective:

> offer several evidence-grounded ways of describing an emotional experience, treat each one as a
> suggestion rather than a verdict, ask useful questions when speaker feedback is available, and
> change or set aside suggestions in response. When feedback is unavailable, the engine may offer a
> clearly bounded autonomous interpretation while keeping alternatives and uncertainty visible.

“Recognition” here means hypothesis generation and calibration. It does not mean recovery of a
hidden true emotion, physiology, diagnosis, or risk state.

## Findings and dispositions

| Area | Finding | Decision | Applied disposition |
| --- | --- | --- | --- |
| Roadmap | Corpus construction preceded the interaction loop and could become the de facto product. | Modify | Stage 1 now defines the loop and synthetic interactions; multi-hypothesis generation precedes participant study. |
| Components | Evidence parser, gate, mapper, and feedback capture were listed, but no clarification selector, revision engine, or lineage ledger existed. | Modify | `INTERACTION_LOOP_V0.1.md` defines the missing first-party components and gates. |
| Standards | v0.1 mainly tested parser evidence and safety; it could not measure hypothesis competition, question utility, or feedback uptake. | Modify | v0.2 separates `current` evidence/boundary checks from `target` loop capabilities. |
| Direct self-report | “I am sad.” was treated only as a negative metaphor control. That contradicts a speaker-guided emotion tool. | Modify | Direct self-report must be preserved without inventing metaphor evidence and without forcing further exploration. |
| Use cases | The central journey ended at review/export, so the interface resembled corpus form filling. | Modify | v0.2 use cases require comparison, active clarification, recomputation, withdrawal, and autonomous boundaries. |
| External controls | GLiNER and HiTZ could be mistaken for product components; adjacent affect resources lacked a loop-specific role. | Modify | They remain evidence controls. MetaNet/SenticNet are possible priors only after review; AffectGPT, RECCON, and EmoBank remain capability or method references. |
| Frozen model results | v0.3.1 Qwen results measure parser/safety behaviour, not the revised loop. | Retain with narrower claim | Cases and result hashes remain unchanged and historical; no closed-loop claim may be derived from them. |
| Current UI | The lab records correction but does not use it, and it emits one candidate. | Retain with explicit limitation | UI is renamed as an emotion-hypothesis lab in evidence-foundation mode and labels target standards as not implemented. |

## Current-versus-target truth table

| Capability | Current source candidate | Required next state |
| --- | --- | --- |
| Exact evidence and assertion scope | Implemented | Retain and independently evaluate. |
| Person-level input gate | Implemented | Retain; extend routing for direct self-report. |
| Multiple distinct emotion hypotheses | Not implemented | Implement a hypothesis-set contract and generator. |
| Direct self-report preservation | Source text is retained, but no explicit categorical-self-report type or central runtime route exists | Add explicit interaction routing and provenance-bearing representation. |
| Discriminating clarification question | Not implemented | Add question-selection contract and tests. |
| Speaker acceptance/rejection | Free correction can be recorded | Add structured candidate response. |
| Feedback-driven recomputation | Not implemented | Re-run hypothesis generation using authorised feedback/context. |
| Withdrawal and lineage | Not implemented | Add immutable revision events and parent links. |
| Bounded autonomous interpretation | Parser can generate evidence/alternatives, but no full hypothesis-set contract | Add alternatives, unknown conditions, and unconfirmed-state guarantees. |

## Files revised by this audit

- `README.md` and `pyproject.toml`: product identity and current limitation.
- `ROADMAP.md`: loop-first stage ordering and gates.
- `docs/INTERACTION_LOOP_V0.1.md`: target architecture and evaluation layers.
- `docs/USE_CASES_V0.2.md`: primary user-assisted and autonomous journeys.
- `src/interogen/resources/test_standards_v0.2.json`: current and target behavioural standards.
- `evaluation/interaction-cases-v0.1.jsonl`: versioned bilingual synthetic target interactions with
  source-role, optional-response, question-utility, and change-history requirements.
- language-lab UI and documentation: evidence-foundation label and target-status display.
- model card, annotation guidance, control protocol, and third-party component notes.

## Release and commit effect

The existing code remains publishable only as an explicitly incomplete pre-alpha foundation. It
must not be described as a completed emotion-recognition loop. The earlier first-commit approval
predated this audit and is superseded until the revised files are staged, the exact index is read,
and validation and privacy checks are repeated.

This audit does not promote a model, import a third-party affect resource, accept participant data,
or claim that any target interaction standard currently passes.

## Post-revision verification

- 89 tests passed with 91.56% statement coverage, including the loopback lab test.
- Ruff checks passed for the changed Python files; `git diff --check` passed.
- Five schemas and nine release records validated; the deterministic synthetic benchmark gate
  passed.
- The revised working-tree scan covered 142 candidate files and produced zero findings.
- A temporary wheel and source archive built successfully; the wheel contains 48 files and both
  standards versions, while the 142-entry source archive contains the new loop documents and no
  raw/private paths.
- `pip check` reported no broken requirements.

These are working-tree checks. They do not satisfy the still-open exact staged-index review.
