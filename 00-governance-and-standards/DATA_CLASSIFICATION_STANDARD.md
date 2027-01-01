# JPAIS-IJC Data Classification Standard

- **Document ID**: `STD-DC-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Data Governance Lead (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Defines the six mandatory data classification tiers for JPAIS-IJC and establishes handling, storage, access, and publication rules for each tier.

## 2. Scope

Applies to all raw judgments, extracted metadata, annotations, knowledge graphs, embeddings, logs, and synthetic datasets across `jpais-ijc/`.

## 3. Definitions

- **Classification Tier**: A binding security and governance label (`P0`, `P1`, `P2`, `P3`, `P4`, `S0`) dictating permissible processing and release.
- **Legal Status vs. Classification**: A court judgment's public availability on a court website does **not** automatically make derivative datasets `P0`; extracted personal data or enrichments may require `P1`–`P4` safeguards.

## 4. Responsibilities

- **Data Steward** (`TO_BE_ASSIGNED`): Proposes initial classification upon registration.
- **Privacy Reviewer** & **Legal and Compliance Reviewer** (`TO_BE_ASSIGNED`): Validate or elevate classification during Stage 3 review.
- **Technical Administrator** (`TO_BE_ASSIGNED`): Enforces storage isolation and `.gitignore` exclusions for `P2`–`P4`.

## 5. Requirements (Classification Matrix)

| Classification | Meaning | Default Treatment |
| :--- | :--- | :--- |
| **P0 — Public Approved** | Explicitly approved for public release | Publish within approved scope |
| **P1 — Public Source, Review Required** | Publicly accessible but not yet approved for republication or processing | Hold pending review |
| **P2 — Internal** | Internal project working materials | Restricted access |
| **P3 — Confidential** | Sensitive or confidential information | Strict access restrictions |
| **P4 — Highly Restricted** | Highly sensitive information or material with substantial privacy/security risks | Isolate; require specific authorisation |
| **S0 — Synthetic** | Artificial test data without real personal records | Publish only after validation |

## 6. Workflow

1. Assign `P1` by default to newly collected public court sources (never `P0` automatically).
2. Assign `S0` only to verified artificial datasets containing zero real personal records.
3. Reclassify to `P0` only after legal review, privacy review, quality validation, and human publication approval.
4. Immediately escalate to `P3` or `P4` if unredacted sensitive personal data (e.g., minors, sexual offences, health, national security) is detected.

## 7. Control Mechanisms

- `schemas/dataset.schema.json` and `schemas/judgment_metadata.schema.json` enforce the enum `["P0", "P1", "P2", "P3", "P4", "S0"]`.
- `validation/validate_governance.py` rejects any `P2`, `P3`, or `P4` dataset marked `RELEASED`, and rejects `P1` datasets marked `RELEASED`.

## 8. Evidence Requirements

Classification rationale documented in `DATA_CLASSIFICATION_REGISTER.csv` and dataset registration YAML/JSON.

## 9. Exceptions

Downgrading a `P3`/`P4` dataset requires documented redaction verification and joint sign-off from the Privacy Reviewer and Legal and Compliance Reviewer.

## 10. Review Cycle

Reviewed annually or upon discovery of unclassified data.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial 6-tier Data Classification Standard | `JPAIS-IJC-GOV-001` |
