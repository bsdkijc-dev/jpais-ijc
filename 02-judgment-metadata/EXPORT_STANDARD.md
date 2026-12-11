# EXPORT STANDARD

**Status:** Provisional Technical Control (`PENDING_GOVERNANCE_APPROVAL`)  
**Implementation:** `services/export_service.py`

## Supported Formats
- `CSV`, `JSON`, `JSONL`, `SQLite`, `DuckDB`

## Export Modes
1. `internal_research`: Includes `PUBLIC`, `INTERNAL`, and `SYNTHETIC_DEMO` records (excludes `RESTRICTED`).
2. `approved_public`: Includes **only** records with `data_classification = PUBLIC`, `publication_eligibility = ELIGIBLE_PUBLIC`, and `human_review_status = APPROVED_FOR_DOWNSTREAM_USE`. Requires explicit `approval_reference`.
3. `synthetic_demo`: Includes **only** `SYNTHETIC_DEMO` records.

Every export writes a manifest (`*_export_manifest.json`) containing `export_id`, `export_timestamp`, `schema_version`, `source_snapshot`, `record_count`, `dataset_classification`, `verification_status_filter`, `provenance_references`, `file_hashes` (SHA-256), and `approval_reference`.
