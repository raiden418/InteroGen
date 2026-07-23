# Project governance

## Current phase

InteroGen is maintainer-led during its pre-alpha phase. Governance is deliberately conservative because changes can affect privacy, cultural representation, and scientific claims.

## Roles

- **Maintainer:** merges code and documentation, publishes releases, and records decisions.
- **Data steward:** reviews consent, provenance, licensing, minimisation, correction, and deletion.
- **Language reviewer:** reviews examples and claims for a documented language variety.
- **Research reviewer:** challenges construct validity, evaluation design, and overclaiming.

One person may temporarily hold multiple roles for synthetic software fixtures, but no non-synthetic data release may be approved by a single person.

## Decision process

Routine reversible engineering changes use pull-request review. Schema changes, new language resources, data-policy changes, mapping changes, collection features, and user-facing interpretations require a public design issue and an explicit maintainer decision. Decisions should state evidence, dissent, risks, reversibility, and a review date.

Safety, privacy, consent, and license concerns may block a change despite technical approval. Perfect synthetic benchmark performance does not override such a block.

## Release authority

A maintainer may publish software only after the automated release checks pass and unresolved blockers are documented. Any dataset release additionally requires data-steward and relevant language review.

## Conflicts of interest

Reviewers should disclose financial, institutional, authorship, or community-representation conflicts relevant to a decision and recuse when independence is materially impaired.
