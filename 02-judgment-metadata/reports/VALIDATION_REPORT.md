# VALIDATION REPORT

**Report Date:** 2026-12-11  
**Test Runner:** `pytest` 9.2.0 on Python 3.11.2

## Automated Test Suite Results
- **Total Tests Collected:** 28
- **Passed:** 28
- **Failed:** 0
- **Execution Time:** 0.38s

## Verified Validation Controls
- Canonical JSON Schema (`judgment_metadata.schema.json`) validation & missing `judgment_id` rejection.
- Semantic schema version compatibility (`1.x.x` accepted, `2.0.0` rejected).
- Deterministic case number & Indonesian date normalisation, including ambiguous numeric date flagging (`05/06/2024`) and incomplete date refusal.
- Unknown court / unknown case type preservation as `UNMAPPED`, and historical court separation (`Landraad Batavia`, `is_historical=True`).
- Missing `source_url`, `source_hash`, and `field_provenance` detection.
- Automated verification guard blocking `VERIFIED` status without `reviewer_role` and `review_timestamp`.
- Restricted data export blocking (`RESTRICTED` records excluded from `approved_public` export).
- SQLite foreign-key integrity and non-overwriting human correction history (`machine_value` vs `verified_value`).
