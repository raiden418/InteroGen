# Security and privacy audit — 2026-07-21, refreshed 2026-07-23

> Post-push refresh note: the revised 143-file staged index was exported and scanned with zero
> findings before root commit `5620da3` was pushed privately on 2026-07-23. The first remote CI run
> exposed a test import-path defect; package construction still passed.

## Scope and decision

This audit covers the pre-Git release candidate tree, runtime package, local web lab, model client,
evaluation tooling, deployment scripts, synthetic release data, package archives, and dependency
environment. Synced `sources/`, raw model runs, personal corpus material, virtual environments,
build output, and model weights are outside the candidate tree and are not release assets.
Private Twitter archive import, validation, and specialised review-benchmark source files were
removed from the public candidate during the positioning refresh.

The reviewed source tree completed its first private **pre-alpha** commit. Public release remains
blocked by failed Python CI, private vulnerability reporting, and default-branch protection. This
decision does not approve any model as a scientific baseline or any use with personal, clinical,
or high-impact data.

## Checks performed

- inspected server bind defaults, request validation, outbound model calls, subprocess use,
  standalone HTML embedding, browser rendering, SSH deployment, and package contents;
- scanned the candidate tree for private keys, common token formats, assigned secrets,
  credential-bearing URLs, private LAN addresses, personal user paths, non-example email
  addresses, symlinks, unexpected binary files, and files over 1 MB;
- verified that raw evaluation output, private data paths, model weights, credentials, the synced
  project mirror, and the local private-review shortcut are excluded by `.gitignore`;
- queried OSV for 37 installed third-party Python packages in the refreshed audit environment;
- ran Ruff, package requirement checks, schema/record validation, the deterministic regression
  gate, package builds, wheel-content inspection, and the automated test suite; and
- inspected generated wheel and source-archive file lists for private or generated artefacts;
- after the content-free private-reporting request form was added, repeated the candidate-tree
  scan and archive build: 131 candidate/source-archive files produced zero findings, and the
  47-file wheel retained all required runtime resources.

## Resolved findings

### Development dependency vulnerability

OSV initially reported `CVE-2025-71176` / `GHSA-6w46-j5rx-g56g` for `pytest 8.4.2`. The issue affects
temporary-directory handling and is fixed in `pytest 9.0.3`. The development constraint now
requires `pytest>=9.0.3,<10`; the audit environment uses 9.1.1. A second 36-package OSV query
returned zero vulnerabilities.

### Private local material

`OPEN_ALTERNATIVE30_TESTBENCH.html` points to an ignored local directory containing private review
material. The file is retained for local convenience but is now explicitly ignored and excluded
from source archives. The associated archive-import, validation, and specialised benchmark tools
are not part of the release candidate. Neither the shortcut nor raw material may appear in the
staged index.

### Accidental network exposure

The language lab remains unauthenticated and therefore binds to loopback by default. The CLI now
rejects non-loopback hosts unless the operator supplies `--allow-network`. Lab responses add a
restrictive content-security policy, no-referrer policy, disabled camera/microphone/geolocation,
`no-store`, and content-type sniffing protection.

### Model-run auditability

Only transient request or server errors are retried. Deterministic schema and offset failures stop
immediately. The runner records per-attempt latency and invalid structured provider output. The
documented protocol routes those artefacts to the ignored raw evaluation directory, but the
explicit `--output` and `--report` paths are not restricted in code; exclusion therefore also
depends on operator discipline and the staged release scan. Raw output can repeat source text and
must be reviewed before it is shared. Mock regression tests verify transient retry, deterministic
stop, per-attempt latency, error history, and invalid-output retention behaviour.

### Audit tooling vulnerability

The refreshed 2026-07-22 OSV query initially found that the audit environment's `pip 25.1.1`
matched five unique advisories represented by ten paired GHSA/PYSEC records. The environment was
upgraded to `pip 26.1.2` using the official PyPI wheel after verifying its published SHA-256
digest. A repeated OSV batch query covering all 37 installed third-party packages returned zero
vulnerability records. `pip` remains local installation tooling, not an InteroGen runtime
dependency.

## Controls verified

- User text is JSON-encoded as one request data field before it reaches the LLM. Generated text
  remains untrusted even after structural validation, exact-source checks, and policy gates.
- Pydantic validation, exact source slicing, input gating, and asserted-evidence filtering occur
  before a candidate interval is returned.
- Standalone reports escape `<`, `>`, `&`, and JavaScript line separators before embedding JSON;
  dynamic browser rendering uses `textContent` or DOM text nodes for model and user text.
- No `eval`, dynamic Python execution, `shell=True`, telemetry, cloud persistence, collection
  endpoint, credential store, or user database is present.
- Ollama binds to Windows loopback and is reached through an explicitly loopback-bound SSH local
  forward; keys and host details are environment inputs rather than repository values.
- Model weights and raw personal/model outputs are excluded from packages and release scans.
- GitHub Actions defaults to read-only workflow-token permissions, cannot approve pull-request
  reviews, and the staged CI further declares only `contents: read`.

## Residual risks and required human controls

1. `--allow-network` exposes an unauthenticated research lab. Do not use it on an untrusted network
   or with personal narratives; a production service would need authentication, TLS, request
   limits, logging policy, and a separate threat review.
2. Direct ASGI deployment can bypass the CLI bind acknowledgement. Documentation and operator
   controls remain necessary.
3. The project has bounded dependencies and Dependabot configuration but no reference-platform
   lockfile. Re-run OSV or an equivalent scanner for each release environment.
4. The automated scanner audits a candidate tree by default. On 2026-07-22 the exact staged index
   was exported to an isolated snapshot and scanned with zero findings; repeat that check after
   any further staged-content change.
5. Local model output remains untrusted and may reproduce identifiers or unsafe interpretations.
   No model output should be committed without case-level review and provenance.
6. The remote repository is private and contains root commit `5620da3`. Private vulnerability
   reporting remains deferred until the public transition. Branch protection is unavailable for
   this private repository under the current plan and must be enabled after a plan or visibility
   change; no further release push should bypass that transition control.
7. This was a source and configuration review, not a penetration test, formal privacy impact
   assessment, ethics review, or scientific validation.
## Release boundary

The first commit may publish code, governance, schemas, synthetic examples, evaluation protocols,
and aggregate engineering findings. It must not publish ignored raw runs, personal corpus data,
reviewer notes, host identifiers, credentials, model weights, or a claim that language reveals a
person's true emotion or physiology.
