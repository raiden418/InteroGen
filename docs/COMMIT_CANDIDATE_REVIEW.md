# First commit — human review checklist

Historical first-commit record: the reviewed root commit was pushed privately as `5620da3` on
2026-07-23. The remaining unchecked items now govern public release, not that completed commit.
A checked item means the contents were inspected, not merely that a command exited zero.

## 1. Repository identity

- [x] Confirm the intended GitHub owner and repository name.
- [x] Confirm or replace `https://github.com/raiden418/InteroGen` in `pyproject.toml`.
- [x] Confirm that `raiden418` is the intended initial package author identity.
- [x] Confirm Apache-2.0 for code/docs and CC0-1.0 for `datasets/pilot-v0.1`.

## 2. Claims and scientific boundary

- [x] Read `README.md`, `ROADMAP.md`, `docs/MODEL_CARD.md`, and both model-comparison audits.
- [x] Confirm that all model scores are described as synthetic engineering boundary results.
- [x] Confirm that no text claims recovery of true emotion, physiology, diagnosis, risk, or a
  universal cultural rule.
- [x] Confirm that machine candidates, speaker self-report, and reviewer judgments remain separate.

## 3. Public data boundary

- [x] Inspect every file under `datasets/`, `schemas/examples/`, and `evaluation/fixtures/`.
- [x] Confirm that every public record is synthetic and that its provenance/license is correct.
- [x] Confirm that no tweet, personal review, participant narrative, real email, precise location,
  health detail, or model output derived from private text is staged.
- [x] Confirm that `evaluation/manual/raw/`, `sources/`, and
  `OPEN_ALTERNATIVE30_TESTBENCH.html` are absent from the staged index.

## 4. Model and benchmark review

- [x] Confirm the v0.3.1 distinction between hard gates and interpretive diagnostics.
- [x] Confirm that rescored Qwen runs preserve source-output and source-manifest hashes.
- [x] If a Gemma aggregate is added later, review it and its license note; never stage weights or
  Ollama storage. Gemma is not required for this first source commit.
- [x] Confirm that no model is promoted before all failed boundary cases receive human disposition.

## 5. Exact staged-index audit

After refreshing the staged index with the revised product-loop files, run:

```bash
git status --short
git diff --cached --stat
git diff --cached --check
git diff --cached
python scripts/audit_release_tree.py
```

- [x] Read the refreshed full output of `git status --short` and `git diff --cached --stat`.
- [x] Search the refreshed staged patch for names, email addresses, private IPs, absolute user paths, tokens,
  keys, personal narratives, and unexpectedly large or binary files.
- [x] Confirm that generated `dist/`, caches, virtual environments, and raw model runs are absent.
- [x] Confirm that the refreshed staged patch contains only files intentionally released under the stated
  licenses.

## 6. Validation evidence

- [x] Ruff passes.
- [x] The full test suite, including the socket-based language-lab test, passes.
- [x] Coverage remains at or above the configured 80% gate.
- [x] Schema/record validation and deterministic regression gates pass.
- [x] Wheel and source archive build; package contents contain no private/raw artefacts.
- [x] `pip check` passes and the current dependency set has a fresh vulnerability scan.

## 7. GitHub controls after push

- [ ] Enable private vulnerability reporting. — Deferred by the maintainer until the private
  repository is made public; this remains a public-release blocker.
- [x] Confirm Actions has read-only default token permissions unless a workflow needs more. — The
  post-push API check reported `default_workflow_permissions: read` and disabled PR approvals.
- [ ] Restore a green `CI` run. — The first push built the package successfully, but Python 3.11
  and 3.13 failed during test collection because bare `pytest` did not include the repository root
  containing `evaluation/` and `scripts/`.
- [ ] Enable branch protection and require the passing Python 3.11, Python 3.13, and Build package
  checks for `main`. — GitHub returned `403` because the current private repository requires a Pro
  plan or public visibility for this feature.
- [x] Review Dependabot alerts and dependency-update permissions. — Dependabot vulnerability
  alerts and automated security updates are enabled; the post-push query returned zero open
  vulnerability alerts. Dependabot opened two GitHub Actions update PRs, both currently inheriting
  the same test-path failure as `main`.
- [ ] Enable secret scanning at the public transition and decide whether to add CodeQL before the
  first public release. Both scanners are currently disabled on the private repository.
- [x] Review issue forms and ensure users are warned not to paste sensitive narratives. — Blank
  issues are disabled, every free-text form carries a scoped data warning, and the public fallback
  for unavailable private vulnerability reporting collects only a broad category and an explicit
  no-sensitive-content acknowledgement.

## Approval record

- Reviewer: `raiden418`
- Review date: `2026-07-22`
- Intended repository: `raiden418/InteroGen` (private)
- Commit message: `Initial pre-alpha source release`
- Approved exceptions and rationale: None. The earlier `pip 25.1.1` local-tooling exception was
  removed after upgrading to `pip 26.1.2` and repeating the 37-package OSV query with zero
  vulnerability records.
- Previous decision: The private first source commit was approved before the 2026-07-22 product-loop
  re-audit. That approval no longer applies to the changed working tree.

## 8. Product-loop positioning refresh

- [x] Maintainer accepted the revised objective: speaker-guided exploration plus bounded autonomous
  emotion-hypothesis generation.
- [x] Separate implemented evidence/safety foundations from target multi-hypothesis,
  clarification, revision, and lineage capabilities.
- [x] Replace the negative-only treatment of direct emotion self-report with a preservation and
  optional-exploration target.
- [x] Keep v0.3.1 model outputs frozen and narrow their claim to parser and boundary behaviour.
- [x] Human-read and approve the revised roadmap, including its human-centred description of
  suggestions that a speaker may reject, refine, or replace.
- [x] Human-read and approve the interaction-loop contract, including plain-language interaction,
  source-role screening, optional low-burden questions, and immutable change history.
- [x] Human-read and approve the v0.2 use cases, including bilingual capability pairs, explicit
  source roles, optional response paths, and context-first handling of literal ambiguity.
- [x] Human-read and approve the v0.2 behavioural standards, including source-role policy,
  optional response paths, question utility, uncertainty representation, and target/current gates.
- [x] Human-read and approve the evidence-foundation lab interface after its plain-language,
  source-aware, warm-purple redesign and browser-based interaction review.
- [x] Stage the revised files and repeat the exact-index diff, secret/privacy scan, build, and
  validation checks.

## 9. Automated pre-commit rerun — 2026-07-22

- [x] Re-run Ruff, the full 94-test suite, the 80% coverage gate, schema/record validation,
  deterministic regression, package builds, `pip check`, OSV dependency lookup, and candidate-tree
  privacy/secret scanning against the revised working tree.
- [x] Confirm the private remote is `raiden418/InteroGen`, initially empty, and not archived or
  disabled; review current Dependabot and automated-security-fix state.
- [x] Record the evidence and limitations in `docs/PRECOMMIT_AUTOMATED_AUDIT_2026-07-22.md`.
- [x] Replace the stale 131-file index with the intentionally selected 143-file candidate and audit
  that exact staged snapshot exported with `git checkout-index`.

- Post-push decision: **Private first source commit complete; public release blocked.** Human
  product-loop review and exact-index auditing remain valid for root commit `5620da3`. A follow-up
  change is required to restore green CI, after which the vulnerability-reporting, branch-rule,
  secret-scanning, and CodeQL decisions above still require maintainer disposition.
