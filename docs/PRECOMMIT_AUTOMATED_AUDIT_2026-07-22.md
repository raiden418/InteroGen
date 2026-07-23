# Pre-commit automated audit — 2026-07-22; exact-index refresh 2026-07-23

## Decision

**The refreshed 143-file staged candidate passed the exact-index audit.** The maintainer completed
the roadmap, interaction-loop, use-case, v0.2-standard, and lab-interface reviews, then explicitly
authorized intentional staging and an exact staged-index audit. The candidate is eligible for a
separately authorized first private source commit. This record does not authorize `git commit`,
`git push`, or public release.

Post-push update: root commit `5620da3` was pushed to private `main` on 2026-07-23. Its package job
passed, while both Python CI jobs failed during test collection because the bare `pytest` command
did not include repository-root tooling modules. That CI configuration issue is a public-release
blocker and does not alter the recorded exact-index contents.

Final transition update: follow-up commits `cf742e5` and `74a6d95` corrected the import path and
ANSI-styled CLI assertion. Commit `74a6d95` passed Python 3.11, Python 3.13, and package CI. The
repository was then made public; private vulnerability reporting, Secret scanning with push
protection, CodeQL default scanning, and strict `main` protection were enabled.

## Audited scope

| Scope | Observed state | Result |
| --- | --- | --- |
| Refreshed Git index after recording final audit state | 143 added files, 12,760 inserted lines | Passed exact-index checks |
| Index-export audit tree | 143 release-candidate files | Zero privacy, secret, binary, symlink, or large-file findings |
| Working tree versus index before final record update | No omitted product-loop source or test files | Complete candidate |
| Remote | `raiden418/InteroGen`, private, root commit `5620da3` on default branch `main` | First private push complete |

The staged snapshot was exported with `git checkout-index` and scanned independently of ignored
working-tree files. It contains no `sources/`, `evaluation/manual/raw/`, `dist/`, `build/`,
`.venv/`, cache, or `OPEN_ALTERNATIVE30_TESTBENCH` path.

## Automated evidence

| Check | Evidence | Result |
| --- | --- | --- |
| Patch hygiene | `git diff --cached --check` | Passed |
| Exact-index privacy and secret scan | 143 exported files; zero findings; no symlink, private path/host, secret, unexpected binary, or oversized-file finding | Passed |
| Ruff | `ruff check src tests evaluation` | Passed |
| Tests | 94 passed; one non-failing Starlette compatibility deprecation warning | Passed |
| Coverage | 91.56%, above the 80% gate | Passed |
| Schemas and records | 5 schemas and 9 records validated | Passed |
| Deterministic benchmark | Synthetic rule-fixture gate | Passed |
| Wheel | 48 files and all required package resources | Passed |
| Source archive | Built from the exported index; revised loop, use-case, control-group, interaction-case, and v0.2-standard assets present | Passed |
| Package exclusions | No `sources/`, raw runs, virtual environment, `dist/`, or `build/` path in the source archive | Passed |
| Installed dependency consistency | `pip check` | Passed |
| Dependency vulnerability query | Most recent 2026-07-22 OSV query: 37 installed PyPI packages, zero vulnerability records; dependency set remains 37 packages | Passed; not index-dependent |

One non-failing warning remains: the installed Starlette compatibility layer reports that its
current `httpx` TestClient integration is deprecated in favour of `httpx2`. It did not change the
test result and is not a first-commit blocker.

## GitHub controls

- GitHub CLI authentication was verified for `raiden418`.
- The repository is public, unarchived, enabled, and retains root commit `5620da3`.
- The post-push Dependabot alert endpoint returned zero open vulnerability alerts.
- Automated security fixes are enabled.
- The first package-build job passed; Python 3.11 and 3.13 CI failed at test collection because
  repository-root `evaluation` and `scripts` modules were absent from the bare-pytest import path.
- Private vulnerability reporting is not enabled; as previously accepted, this remains a public-
  release blocker rather than a private first-source-commit blocker.
- Branch protection cannot currently be enabled for this private repository under the present
  GitHub plan. This remains a public-release/control follow-up and should be reconsidered after the
  first reviewed commit or a plan/visibility change.

## Remaining gates

No repository-control blocker remains for the first public source release. The historical
pre-commit evidence remains bounded to the audited snapshot; future changes must pass protected
branch CI. Scientific validation and model-promotion gates remain separate.

Any later content change requires at least patch hygiene and privacy scanning to be repeated; code,
test, dependency, or packaging changes require the corresponding validation checks again.

The incomplete Gemma cross-family run and live-model failure dispositions continue to block model
promotion, not the first pre-alpha source commit. The repository must continue to describe the
current implementation as an evidence and safety foundation, not as a completed autonomous or
speaker-guided emotion-recognition loop.
