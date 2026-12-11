# JPAIS-IJC Incident Response Standard

- **Document ID**: `STD-IR-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Technical Administrator (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Defines rapid containment, investigation, notification, and recovery procedures for data leaks, accidental publication of restricted records, schema/provenance tampering, or security incidents.

## 2. Scope

Applies to all local environments, Git repositories, datasets, and published portals under JPAIS-IJC.

## 3. Definitions

- **Severity 1 (Critical)**: Accidental exposure of `P3`/`P4` data, unredacted PII, or secrets in Git/public platforms.
- **Severity 2 (High)**: Accidental release of unapproved `P1`/`P2` data or broken provenance integrity.
- **Severity 3 (Medium/Low)**: Validation failure or non-sensitive configuration defect.

## 4. Responsibilities

- **Technical Administrator** (`TO_BE_ASSIGNED`): Executes immediate containment (take down, revoke keys, rewrite/purge leaked Git history if needed).
- **Privacy Reviewer** & **Legal and Compliance Reviewer** (`TO_BE_ASSIGNED`): Assess legal/privacy impact and notification duties.
- **Project Governance Lead** (`TO_BE_ASSIGNED`): Approves post-incident remediation and closure.

## 5. Requirements

1. **Immediate Containment**: Transition affected dataset `publication_status` to `WITHDRAWN` immediately upon Severity 1/2 detection.
2. **Evidence Preservation**: Preserve logs and timestamps before remediation.
3. **Root-Cause & Corrective Action**: Document findings and update `RISK_REGISTER.md` within 5 business days.

## 6. Workflow

Detect -> Contain (`WITHDRAWN` / Isolate) -> Assess Severity -> Notify Governance Lead -> Remediate -> Post-Incident Review.

## 7. Control Mechanisms

`WITHDRAWN` lifecycle state in `DATASET_PUBLICATION_STANDARD.md` and automated pre-commit/validation checks.

## 8. Evidence Requirements

Incident timeline log, containment confirmation, and post-incident report.

## 9. Exceptions

Containment actions may be executed immediately without prior committee meeting; formal review follows within 24 hours.

## 10. Review Cycle

Reviewed annually and after any Severity 1 or 2 incident.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Incident Response Standard | `JPAIS-IJC-GOV-001` |
