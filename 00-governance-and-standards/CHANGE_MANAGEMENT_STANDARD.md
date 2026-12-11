# JPAIS-IJC Change Management Standard

- **Document ID**: `STD-CM-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Project Governance Lead (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Establishes controlled, auditable procedures for modifying governance documents, JSON schemas, classification rules, validation scripts, and released datasets.

## 2. Scope

Applies to all changes affecting `jpais-ijc/00-governance-and-standards/` and downstream module contracts.

## 3. Definitions

- **Change Request (CR)**: Structured proposal (`templates/change_request_template.md`) detailing rationale, impact, rollback plan, and required approvals.

## 4. Responsibilities

- **Data Steward** / **Technical Administrator** (`TO_BE_ASSIGNED`): Submits CRs and updates `CHANGE_LOG.md` and `VERSION_REGISTER.csv`.
- **Project Governance Lead** (`TO_BE_ASSIGNED`): Approves governance/schema changes after technical and legal review.

## 5. Requirements

1. **No Unapproved Changes**: Breaking schema changes (`MAJOR`) or policy changes require human approval before merging.
2. **Impact & Rollback Plan**: Every CR must state backward-compatibility impact and a concrete rollback procedure.
3. **Test Verification**: All `pytest` and `validation/` checks must pass before any CR is approved.

## 6. Workflow

Draft CR (`templates/change_request_template.md`) -> Impact Assessment -> Automated Tests -> Human Review -> Approval -> Apply Change -> Update `CHANGE_LOG.md` & `VERSION_REGISTER.csv`.

## 7. Control Mechanisms

`VERSION_REGISTER.csv`, `CHANGE_LOG.md`, and `validation/validate_governance.py`.

## 8. Evidence Requirements

Completed CR form, test output, and approval record.

## 9. Exceptions

Emergency security containment follows `INCIDENT_RESPONSE_STANDARD.md` with retrospective CR within 24 hours.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Change Management Standard | `JPAIS-IJC-GOV-001` |
