## Purpose

Describe the problem and the smallest change that addresses it.

## Validation

- [ ] Tests added or updated where behaviour changed.
- [ ] `ruff check src tests evaluation` passes.
- [ ] `pytest --cov=interogen --cov-fail-under=80` passes.
- [ ] Schema and deterministic benchmark gates pass.
- [ ] `python scripts/audit_release_tree.py` reports no privacy or secret findings.

## Research and safety review

- [ ] I distinguish engineering assumptions from empirical findings.
- [ ] I have not added personal, scraped, health, or otherwise sensitive data.
- [ ] New examples are synthetic or have documented provenance and license.
- [ ] Machine output remains separate from speaker self-report.
- [ ] The change does not introduce diagnosis, hidden-state claims, or unsupported cultural generalisation.

## Data, dependency, and compatibility impact

List schema, prompt, model, data-license, dependency, or backward-compatibility effects. Write “none” where appropriate.

## Known limitations

Describe failure cases and work that is intentionally out of scope.
