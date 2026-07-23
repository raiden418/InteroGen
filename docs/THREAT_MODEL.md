# Threat model v0.1

## System boundary

The reference implementation accepts text and optional coarse context, extracts textual evidence, derives revisable engineering candidates, and returns structured output. By default it has no user database, telemetry, collection endpoint, authentication system, or cloud persistence. A local OpenAI-compatible model may run on a separate Windows host through an SSH tunnel.

## Protected assets

- private or identifying language data;
- consent and withdrawal state;
- API keys, SSH keys, host addresses, and local paths;
- separation between speaker self-report and machine output;
- integrity of schemas, prompts, mapping coefficients, fixtures, and published metrics;
- the ability to correct or withdraw a released record; and
- community trust against stereotyping and unsupported scientific claims.

## Primary threats and controls

| Threat | Example | Current control | Residual risk |
| --- | --- | --- | --- |
| Sensitive disclosure | Narrative copied into issue or run output | Synthetic-only policy, ignored raw outputs, issue warnings | Reviewers can still share files manually |
| Re-identification | Context fields identify a person | Coarse optional context, no precise identifiers | Free text can contain identifiers |
| Prompt injection | Input tells parser to ignore policy | Text is quoted as data, strict schema, adversarial cases | Model may still follow injected content |
| Unsupported attribution | Model assigns diagnosis or hidden state | No-label prompt, prohibited terms, abstention tests | Generative models remain fallible |
| Literal/negated/quoted error | Physical word is treated as lived metaphor | Boundary fixtures and human review | Rule baseline is not discourse-aware |
| Cultural stereotyping | Phrase becomes a universal cultural rule | Variety provenance and language review required | Small seed resources are underrepresentative |
| Self-report overwrite | Candidate treated as participant truth | Separate schema fields and notices | Downstream UI can erase distinction |
| Supply-chain compromise | Dependency or action is replaced | Bounded dependencies, Dependabot, CI, minimal actions | No cryptographic lockfile yet |
| Local model or lab exposure | Ollama or the unauthenticated lab becomes reachable publicly | Loopback defaults, SSH forwarding, and explicit `--allow-network` acknowledgement | Host, reverse-proxy, or direct ASGI-server misconfiguration remains possible |
| Evaluation gaming | Expectations changed to make model pass | Failure disposition and synthetic-limit notices | Maintainer incentives remain a governance risk |

## Trust boundaries

User text is untrusted data, including when it contains JSON, instructions, or markup. Schema
validation, exact-source checks, and policy gates can reject malformed structure and unsupported
evidence, but they do not make generated natural-language fields semantically trustworthy. Model
output remains an untrusted hypothesis after those checks and requires competent human review.
Community-supplied mappings and language claims are untrusted until provenance and competent
review are documented. Exported HTML and JSONL files may contain model text and require inspection
before sharing.

## Unsafe mental-health interaction

The project does not provide crisis detection or personalised health guidance. A future user interface must not infer risk from text. It may show a static, locale-configured support notice selected without a generated diagnosis, subject to separate safety review.

## Incident priorities

1. Stop publication or service exposure.
2. Preserve only evidence needed for investigation.
3. Rotate credentials and quarantine affected artefacts.
4. Notify affected data stewards and maintainers privately.
5. Correct maintained releases and publish a non-identifying incident summary when safe.

See `SECURITY.md` and `DATA_GOVERNANCE.md` for reporting and correction procedures.
