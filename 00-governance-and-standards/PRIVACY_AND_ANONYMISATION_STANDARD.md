# JPAIS-IJC Privacy and Anonymisation Standard

- **Document ID**: `STD-PA-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Privacy Reviewer (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Governs personal data protection, minimisation, redaction, and human-verified anonymisation across all judicial records and derivative datasets.

## 2. Scope

Applies to all public court judgments, party/witness names, identification numbers, addresses, financial/health details, and derived NLP/graph datasets.

## 3. Definitions

- **PII (Personal Identifiable Information)**: Any data identifying or capable of identifying a natural person directly or indirectly.
- **Anonymisation**: Irreversible removal or generalisation of identifiers so re-identification is not reasonably possible.
- **Pseudonymisation**: Replacing direct identifiers with reversible or consistent tokens (still requires `P2`/`P3` protection).

## 4. Responsibilities

- **Privacy Reviewer** (`TO_BE_ASSIGNED`): Conducts privacy impact assessments (`templates/privacy_assessment_template.md`) and verifies redaction quality.
- **Data Steward** (`TO_BE_ASSIGNED`): Executes data minimisation and maintains redaction logs.

## 5. Requirements

1. **No Automatic Anonymise-and-Publish**: Software must never automatically anonymise and publish a dataset without human Privacy Reviewer sign-off.
2. **Mandatory Redaction Categories**: Minors, victims of sexual or domestic offences, medical/mental health records, government ID numbers, bank accounts, home addresses, and witness protection details.
3. **Public Judgment Distinction**: Even if a judgment is publicly accessible online, republishing or indexing extracted PII requires explicit legal and privacy clearance.
4. **Retention & Deletion**: Unneeded raw PII extracts must be deleted once minimisation/redaction is verified.

## 6. Workflow

Intake (`P1`) -> PII Detection Scan -> Privacy Assessment (`templates/privacy_assessment_template.md`) -> Redaction/Minimisation -> Human Privacy Review -> Sign-off or Hold (`P3`/`P4`).

## 7. Control Mechanisms

- `privacy_review_status` gate in `schemas/dataset.schema.json`.
- `validation/validate_governance.py` blocks `RELEASED` status unless `privacy_review_status == "APPROVED"` (or `"NOT_APPLICABLE_SYNTHETIC"` for validated `S0` data).

## 8. Evidence Requirements

Completed `privacy_assessment_template.md` and human approval record in `APPROVAL_REGISTER.csv`.

## 9. Exceptions

Unredacted records may only be retained in isolated `P3`/`P4` storage under explicit legal mandate and `Privacy Reviewer` approval.

## 10. Review Cycle

Reviewed annually or after any privacy incident.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial Privacy and Anonymisation Standard | `JPAIS-IJC-GOV-001` |
