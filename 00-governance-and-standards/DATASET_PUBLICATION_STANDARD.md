# Dataset Publication Standard (`GOV-001`)

**Status:** `DRAFT_PENDING_HUMAN_RATIFICATION`

- No real-world judicial dataset may be published to GitHub, Kaggle, or external portals without explicit human release approval (`REV-*`), privacy clearance, and `GOV-001` ratification.
- Every export must include a cryptographic manifest (`export_id`, `record_count`, `schema_version`, `file_hashes`, `classification`, `approval_reference`).
- `S0_SYNTHETIC` datasets must be explicitly labeled synthetic and isolated from real records.
