# HUMAN VERIFICATION PROTOCOL

**Status:** Provisional Technical Control (`PENDING_GOVERNANCE_APPROVAL`)  
**Implementation:** `services/review_service.py`

## Workflow States
`EXTRACTED` -> `SCHEMA_VALIDATED` -> `QUALITY_CHECKED` -> `PENDING_HUMAN_REVIEW` -> `VERIFIED` -> `APPROVED_FOR_DOWNSTREAM_USE`

Alternative outcomes: `NEEDS_CORRECTION`, `INCOMPLETE`, `DISPUTED`, `REJECTED`, `WITHDRAWN`.

## Non-Destructive Correction Rules
- Human reviewers can `CONFIRM`, `CORRECT`, `MARK_UNAVAILABLE`, or `FLAG_CONFLICT` on individual fields with evidence and notes.
- Machine-extracted values (`metadata_fields.machine_value`) are **never overwritten** when a reviewer supplies a correction (`metadata_fields.verified_value`).
- All reviews create immutable entries in `metadata_reviews`, `metadata_versions`, and `audit_logs`.
