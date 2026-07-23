# Data governance

## Current collection status

InteroGen does not operate a collection endpoint and does not accept personal narratives or participant data. The public pilot contains four synthetic records only. Community data collection remains closed until the Stage 0 governance gate in `ROADMAP.md` is independently reviewed.

## Data classes

| Class | Public repository | Examples | Required handling |
| --- | --- | --- | --- |
| Synthetic | Allowed after review | Invented fixtures | Explicit protocol and license |
| Public domain | Not yet accepted | Verified historical text | Source and status verification |
| Consented public | Closed | Participant-authorised record | Consent, withdrawal, review, release license |
| Restricted research | Prohibited in Git | Sensitive consented material | Separate approved environment and DUA |
| Unconsented or scraped | Prohibited | Chats, forums, health posts | Do not collect or process |

## Data minimisation

Collect only fields required for a documented research question. Precise time, location, contacts, account identifiers, device identifiers, third-party information, and free-form clinical history are outside the public schema. Context must be voluntarily supplied and coarsened before review.

## Provenance and consent

Every record must identify source type, consent tier, collection protocol, license, review status, and schema version. Consent for research, model training, and public release are separate decisions. Silence, public visibility, or acceptance of a code contribution is not consent to use personal language data.

## Review and release

At least two roles are required before any non-synthetic release: a data steward responsible for consent and privacy, and a language reviewer competent in the documented variety. Maintainers must record unresolved disagreement, run re-identification and harmful-content review, and publish a dataset card and release manifest.

No raw submission is automatically published or used for training. Public exports must separate speaker self-report from model-generated candidates and must not imply diagnosis or hidden physiology.

## Correction and deletion

For repository data, open a GitHub issue using the data correction template. Do not repeat sensitive text in the issue; identify the release and record ID only. For a privacy-sensitive request, use private vulnerability reporting as described in `SECURITY.md`.

Maintainers will:

1. acknowledge the request and verify authority without collecting unnecessary identity documents;
2. quarantine the affected record from future releases;
3. correct or remove it from the default branch and maintained release artefacts;
4. publish a non-identifying correction or tombstone in the release manifest; and
5. document that deletion cannot recall independent clones, caches, or already downloaded releases.

Withdrawn records must not be reused in new training, evaluation, demonstrations, or derived releases. Derived annotations that can be linked back to the record are withdrawn with it.

## Retention and access

No private data store exists in v0.1. If a future study collects data, its protocol must define encryption, named access roles, retention dates, backup deletion, incident response, and jurisdiction before collection begins. Local model outputs are ignored by Git and must be reviewed before sharing.

## Incidents

Credential exposure, accidental personal-data publication, re-identification, consent mismatch, or unsafe generated attribution is a data incident. Stop distribution, preserve minimal evidence, rotate affected credentials, quarantine artefacts, and report privately through `SECURITY.md`.

## Governance changes

Material changes to consent, licensing, public-release criteria, or deletion handling require a public proposal and maintainer decision record. They do not retroactively expand prior consent.
