# METADATA VALIDATION STANDARD

Implemented in `validation/`:
- **Schema & Version (`validate_metadata.py`)**: Validates records against `schemas/judgment_metadata.schema.json` (Draft 2020-12) and enforces major version `1.x.x` compatibility. Blocks automated processes from marking records `VERIFIED` or `APPROVED_FOR_DOWNSTREAM_USE` without `reviewer_role` and `review_timestamp`.
- **Dates (`validate_dates.py`)**: Validates ISO 8601 format and flags ambiguous or incomplete dates.
- **Case Numbers (`validate_case_numbers.py`)**: Verifies deterministic normalisation consistency.
- **Sources & Provenance (`validate_sources.py`)**: Checks `source_url`, `source_hash`, and `field_provenance`.
- **Relationships (`validate_relationships.py`)**: Prevents `RESTRICTED` or `SYNTHETIC_DEMO` records from being marked `ELIGIBLE_PUBLIC`.
- **Completeness (`validate_completeness.py`)**: Computes core field completeness ratio.
