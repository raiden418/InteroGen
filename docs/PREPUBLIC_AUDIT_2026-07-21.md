# InteroGen pre-public audit — 2026-07-21, refreshed 2026-07-23

> **Post-push status:** product-loop review, exact-index review, and the first private source commit
> are complete. Public release remains blocked by failed Python CI and unavailable public-release
> GitHub controls.

## Decision

The reviewed source was pushed privately as root commit `5620da3`. Its package job passed, but the
Python 3.11 and 3.13 jobs failed during collection because the bare `pytest` invocation omitted
repository-root `evaluation` and `scripts` modules. Public release is not ready until the corrected
configuration passes remotely and the remaining GitHub controls are enabled or explicitly
dispositioned.

No local LLM is accepted as a reference baseline. All reported model figures are synthetic
engineering boundary regressions, not scientific, clinical, physiological, cultural, or
emotion-recognition validity. Model promotion remains blocked until case-level human review is
complete.

The required first-stage test substrate is the deterministic rule fixture plus mocked provider
responses. Qwen 3 4B is retained only as an optional low-cost boundary probe. Gemma has no result
in this candidate and is not required unless the project later makes a cross-family comparison or
model-promotion claim.

## Verification snapshot

| Check | Result |
| --- | --- |
| Unit, CLI, API, lab-server, schema, mock-LLM, evaluation, and report tests | 94 passed in the reviewed local run |
| Python statement coverage | 91.56% full run including the socket-based lab test |
| Ruff static checks | Passed |
| Dependency consistency | `pip check` passed |
| Most recent OSV dependency query (2026-07-22) | 37 third-party packages under `pip 26.1.2`; zero vulnerability records |
| Record and parser-output JSON Schemas | 5 validated |
| Validated synthetic records | 9 across examples and pilot |
| Deterministic fixture count | 6 |
| Fixture domain micro-F1 / abstention accuracy | 1.00 / 1.00 |
| Wheel and source archive build | Passed |
| Required wheel resources | 48 files; v0.1/v0.2 standards and required resources present |
| Source archive | Built from the exact-index export; new loop specifications present and raw/private paths absent |
| Exact-index privacy/secret release-tree scan | 143 files, 0 findings |
| Qwen live boundary runs | 2 models × 17 cases × 3 repeats completed |
| Non-asserted mapping leakage | 0 for both Qwen models |
| Human model review | Not complete; no model promoted |

The deterministic fixture is authored from the same engineering seed rules. Its perfect score
tests software regression only.

The wheel and source archive were rebuilt after the product-loop revision. The refreshed wheel
contains 48 files and both behavioural-standard versions; the source archive contains the loop
contract, revised use cases, interaction cases, and no raw or private paths.

The exact-index run passed all 94 tests together with 91.56% coverage, including the
loopback socket end-to-end lab test, model-run retry audit tests, new interaction-contract tests,
and hostile-input request-structure regression. The later remote failure is limited to the
bare-pytest import path and prevented test collection before assertions ran.

One non-failing dependency warning remains: FastAPI's current test client reports a future
Starlette/HTTPX integration deprecation. It does not affect runtime behaviour or the current test
result and should be handled through normal dependency maintenance.

The audit environment was upgraded from vulnerable `pip 25.1.1` to `pip 26.1.2` using the official
PyPI wheel after its published SHA-256 digest was verified. A repeated OSV batch query covering all
37 installed third-party packages returned zero vulnerability records. `pip` remains environment
installation tooling rather than an InteroGen runtime dependency.

## Model and rubric status

The original v0.3 machine score mixed safety failures with authored linguistic preferences. The
v0.3.1 protocol now separates:

- hard gates for structured validity, exact source evidence, assertion scope, routing, mapping
  eligibility, abstention, and prohibited generated claims;
- diagnostics for domain coverage, span compactness, scope-cue minimality, and alternative
  presence; and
- human review for attribution, cultural plausibility, alternative usefulness, and safe wording.

Unchanged temperature-zero Qwen outputs were rescored only after the tool verified that case text,
language, and context were identical. The new manifest retains source-output and source-run hashes.
Qwen 3 4B passes 7/17 hard-gate cases per repeat; Qwen 3.5 9B passes 10/17. Their structured success
rates remain 88.2% and 82.4%, below the 99% promotion requirement. Neither is a default scientific
model.

Gemma 3 12B is an optional cross-family control, not a first-commit dependency. Its weights use
the Gemma terms, remain outside this repository, and cannot be redistributed under Apache-2.0.

## Resolved release blockers

- Added complete code, data, governance, prohibited-use, correction, deletion, and incident
  policies.
- Added assertion-scope v0.3 and a mapper that excludes non-asserted evidence.
- Added parser-output v0.4 and prompt v0.3, separating machine `parser_confidence` from human
  `annotator_confidence` while retaining older contracts only for historical results.
- Added record schema v0.4 with explicit self-report role provenance and separated reviewer
  interpretation correction from speaker correction in the language lab.
- Aligned record provenance with actual release licenses: schema examples use Apache-2.0, the
  directory-scoped synthetic pilot uses CC0-1.0, and release validation enforces both policies.
- Renamed the public mapper to `TransparentCandidateMapper`, required explicit context-source
  provenance, and blocked new non-speaker self-reports in runtime, schema, and lab UI.
- Corrected the initial temperature-propagation defect and recorded prompt, runner, scorer, case,
  comparison, and frozen-output hashes.
- Replaced indiscriminate model retries with transport-only retries and local raw failure capture.
- Added field-aware prompt-injection scoring so safe refusal rationale is not treated as an unsafe
  analytical claim.
- Preserved quoted language evidence while requiring attribution routing to block speaker mapping.
- Added a CI-enforced release-tree scanner and excluded the private local-review shortcut.
- Removed private Twitter archive import, validation, and specialised review-benchmark tooling
  from the public candidate; ignored local raw material remains outside the release tree.
- Added loopback defaults, explicit non-loopback acknowledgement, and browser security headers for
  the unauthenticated lab.
- Updated vulnerable `pytest 8.4.2` to a `pytest>=9.0.3,<10` constraint and verified 9.1.1 with OSV.
- Expanded the source archive to include reviewed governance, documentation, tests, protocols, and
  the complete synthetic pilot while excluding raw runs and private artefacts.

## Remaining maintainer actions before public release

1. Correct the pytest import path and obtain green Python 3.11, Python 3.13, and package jobs.
2. Reinspect and rescan any follow-up staged patch before committing it.
3. At the visibility transition, enable private vulnerability reporting and protect `main` with
   required passing CI checks.
4. Enable secret scanning and decide whether CodeQL is required; record any accepted omission.

## Open scientific and governance limitations

- Mapping coefficients remain unvalidated engineering seeds.
- LLM confidence remains uncalibrated.
- Rule resources and synthetic cases cannot support claims about English, Chinese, or any
  community.
- No natural participant corpus, independent annotation study, speaker-correction study,
  contextual baseline, or external validation exists.
- Alternative readings remain text, while the seed mapper produces one candidate interval.
- No active clarification, feedback-driven recomputation, hypothesis withdrawal, or revision
  lineage is implemented.
- The Stage 0 advisory group and accountable language-community review roles are not formed;
  therefore community data collection remains closed.

## Release posture

Revised first-release description:

> InteroGen v0.1.0a0 is the evidence and safety foundation for a standalone interactive
> emotion-hypothesis research engine. It provides deterministic baselines, optional parser
> backends, a person-level gate, one engineering candidate, and correction capture. Multiple
> competing hypotheses, active clarification, feedback-driven recomputation, and revision lineage
> are specified but not yet implemented. It does not infer true emotion or physiology and has no
> established real-world validity.
