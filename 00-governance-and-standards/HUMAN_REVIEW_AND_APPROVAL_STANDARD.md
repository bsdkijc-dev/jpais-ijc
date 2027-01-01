# JPAIS-IJC Human Review and Approval Standard

- **Document ID**: `STD-HRA-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Project Governance Lead (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Enforces mandatory human-in-the-loop authority for legal, privacy, quality, annotation, and publication decisions, prohibiting automated software self-approval.

## 2. Scope

Applies to all `APPROVAL_REGISTER.csv` entries, `schemas/approval.schema.json` records, and lifecycle transitions to `HUMAN_APPROVED` or `RELEASED`.

## 3. Definitions

- **Human Approval**: An explicit, attributable decision (`APPROVED`, `APPROVED_WITH_CONDITIONS`, `REJECTED`, `DEFERRED`) recorded by an authorised human reviewer.

## 4. Responsibilities

- **Legal and Compliance Reviewer**, **Privacy Reviewer**, **Independent Quality Reviewer**, **Research and Annotation Reviewer**, **Publication Approver** (`TO_BE_ASSIGNED`): Execute domain-specific human reviews.

## 5. Requirements

1. **Human-Only Decision**: `reviewer_role` and `reviewed_by` must identify a human governance role, never `AUTOMATED`, `AI`, `BOT`, or `SYSTEM`.
2. **Separation of Duties**: `submitted_by` and `reviewed_by` must not be the same individual/role for publication approvals.
3. **Mandatory Evidence**: Every approval must cite an `evidence_reference` (e.g., checklist, validation report, or privacy assessment).
4. **No Pre-Approved Defaults**: Newly generated documents and registers must default to `PROPOSED`, `DRAFT`, or `PENDING_HUMAN_REVIEW`.

## 6. Workflow

Submission -> Automated Pre-Check -> Human Review (`templates/human_approval_template.md`) -> Decision Recorded (`schemas/approval.schema.json` + `APPROVAL_REGISTER.csv`).

## 7. Control Mechanisms

`validation/validate_governance.py` rejects any approval record where `reviewer_role` indicates automation or `decision` is missing/invalid.

## 8. Evidence Requirements

Completed `templates/human_approval_template.md` and `APPROVAL_REGISTER.csv` entry.

## 9. Exceptions

None. Human authority cannot be delegated to software.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial Human Review and Approval Standard | `JPAIS-IJC-GOV-001` |
