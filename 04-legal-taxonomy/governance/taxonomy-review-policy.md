# Taxonomy Review Policy

**Status:** PROPOSED  
**Version:** 1.0.0

## 1. Human-in-the-Loop Requirement
- Machine-generated or agent-proposed concepts remain suggestions (`PENDING_HUMAN_REVIEW`).
- A concept cannot transition to `APPROVED` or `ACTIVE` if it lacks a definition, valid provenance, or verified legal source reference.

## 2. Review Record Requirements
Every review decision must record:
- `reviewer_role` (or authorized reviewer identifier; never fabricate real appointments)
- `review_date` (ISO-8601 UTC)
- `decision` (`APPROVE`, `REJECT`, `REQUEST_REVISION`, `DEFER`)
- `rationale`
- `source_examined`
- `previous_status` and `new_status`
- `audit_event_id`
