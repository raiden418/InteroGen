# Security policy

## Supported versions

InteroGen is pre-release research software. Only the latest commit on the default branch receives security fixes. No release is currently suitable for production, clinical, or safety-critical use.

## Report a vulnerability or privacy incident

Do not open a public issue for vulnerabilities, leaked credentials, private narratives, re-identification risks, or unsafe model behaviour involving identifiable people.

Use the repository's **Security → Report a vulnerability** private reporting form. Include:

- affected version or commit;
- minimum reproduction steps;
- likely impact and data exposure;
- whether any secret or personal data is still accessible; and
- a safe way for maintainers to validate the report.

If private vulnerability reporting is not yet enabled, do not post the details publicly. Use the
**Private reporting request** issue form, select only a broad category, and leave the title generic.
That public form is only a request for a private reporting path; it must contain no incident details.

## Response targets

Maintainers aim to acknowledge a report within seven days, assess severity within fourteen days, and publish a remediation plan or bounded status update within thirty days. These are targets, not a service-level agreement.

## Scope

Reports may cover code, schemas, prompts, deployment scripts, published datasets, generated evaluation artefacts, or documentation that could lead users to unsafe claims. Third-party model services and dependencies should also be reported upstream when appropriate.

## Safe harbour

Good-faith research that avoids privacy violations, service disruption, persistence, lateral movement, and data exfiltration is welcome. Stop testing and report immediately if you encounter personal data or credentials.
