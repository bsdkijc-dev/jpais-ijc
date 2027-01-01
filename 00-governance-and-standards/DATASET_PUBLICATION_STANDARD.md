# JPAIS-IJC Dataset Publication Standard

- **Document ID**: `STD-DP-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Publication Approver (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Governs the strict 9-stage release lifecycle and mandatory human/automated gates required before any JPAIS-IJC dataset may be published.

## 2. Scope

Applies to all internal releases, public GitHub/portal releases, and private/public benchmark bundles.

## 3. Definitions

- **Publication Gate**: Mandatory verification step required to transition between lifecycle states.

## 4. Responsibilities

- **Publication Approver** (`TO_BE_ASSIGNED`): Grants final `HUMAN_APPROVED` -> `RELEASED` authorisation.
- **Legal and Compliance Reviewer** & **Privacy Reviewer** (`TO_BE_ASSIGNED`): Certify legal and privacy clearance.
- **Technical Administrator** (`TO_BE_ASSIGNED`): Executes automated pre-release validation.

## 5. Requirements (Release Lifecycle)

```
DRAFT -> REGISTERED -> QUALITY_CHECKED -> LEGAL_REVIEWED -> PRIVACY_REVIEWED -> HUMAN_APPROVED -> RELEASED -> MONITORED -> REVISED / WITHDRAWN
```

A dataset **cannot** reach `RELEASED` unless:
1. `classification` is `P0` or `S0` (never `P1`, `P2`, `P3`, or `P4`).
2. `legal_review_status == "APPROVED"`.
3. `privacy_review_status` is `"APPROVED"` (or `"NOT_APPLICABLE_SYNTHETIC"` for validated `S0`).
4. `quality_status == "PASSED"`.
5. `provenance_reference` is valid and resolves.
6. `approval_reference` links to a human-signed record in `APPROVAL_REGISTER.csv` with `decision == "APPROVED"`.
7. Automated checks (`validate_governance.py`) pass with exit code `0`.

## 6. Workflow

Submit `templates/data_release_checklist.md` -> Run `validate_governance.py` -> Human Review -> Record in `APPROVAL_REGISTER.csv` -> Publish -> Monitor.

## 7. Control Mechanisms

`validation/validate_governance.py` enforces all 10 automated publication checks and fails with non-zero exit code if any gate is violated. Automated validation never substitutes for human approval.

## 8. Evidence Requirements

Completed release checklist, validation audit log, and human approval record.

## 9. Exceptions

None. Emergency withdrawal (`WITHDRAWN`) may be triggered immediately by the Project Governance Lead, Legal Reviewer, or Privacy Reviewer.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial Dataset Publication Standard | `JPAIS-IJC-GOV-001` |
