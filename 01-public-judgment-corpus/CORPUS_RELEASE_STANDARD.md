# Corpus Release Standard

Release gating (`services/release_gate.py`) and export (`services/export_service.py`) enforce:
- Complete, verified provenance (`provenance_records.provenance_verified = 1`).
- Valid SHA-256 integrity (`document_integrity_status = VALID`).
- Human privacy clearance (`REVIEWED_ELIGIBLE_FOR_NEXT_GATE` + `human_review_records`).
- Exclusion of all `RESTRICTED`, `CONFIDENTIAL_QUARANTINE`, and `REJECTED_FOR_RELEASE` documents.
- Generation of a cryptographic export manifest (`export_id`, `export_timestamp`, `export_version`, `record_count`, `schema_version`, `source_snapshot`, `file_hashes`, `classification`, `approval_reference`).
- Public release of real-world judicial records remains `PENDING_GOVERNANCE_APPROVAL` until `GOV-001` is completed.
