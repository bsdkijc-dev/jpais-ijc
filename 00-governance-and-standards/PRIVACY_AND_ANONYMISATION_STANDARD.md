# Privacy and Anonymisation Standard (`GOV-001`)

**Status:** `DRAFT_PENDING_HUMAN_RATIFICATION`

- Every judicial document must undergo preliminary automated screening (`privacy_risk_scanner.py`) and mandatory human review before downstream eligibility.
- Flagged documents (NIK, telephone, email, residential addresses, financial accounts, child/minor cases, protected witnesses, confidential attachments) must be quarantined immediately.
- Original court documents must never be silently altered or auto-redacted; any redaction must be human-approved and stored as a separate `REDACTED_DERIVATIVE` version.
