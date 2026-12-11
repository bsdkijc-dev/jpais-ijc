# METADATA INVENTORY REPORT

**Report Date:** 2026-12-11  
**Agent:** `JPAIS-IJC-META-003`

## Dependency Gap Inventory
- `jpais-ijc/00-governance-and-standards/`: **NOT PRESENT IN SANDBOX** (`DATA_GOVERNANCE_POLICY.md`, `DATA_CLASSIFICATION_STANDARD.md`, `METADATA_STANDARD.md`, `PROVENANCE_AND_TRACEABILITY_STANDARD.md`, `DATA_QUALITY_STANDARD.md`, `PRIVACY_AND_ANONYMISATION_STANDARD.md`, `HUMAN_REVIEW_AND_APPROVAL_STANDARD.md`). All institutional policy dependencies marked `PENDING_GOVERNANCE_APPROVAL`.
- `jpais-ijc/01-public-judgment-corpus/`: **NOT PRESENT IN SANDBOX** (`corpus_master.csv`, `document_inventory.csv`, `source_registry/sources.csv`).

## Implemented Module Inventory (`jpais-ijc/02-judgment-metadata/`)
- **Schemas (`schemas/`)**: 5 JSON Schema Draft 2020-12 files (`judgment_metadata`, `court`, `case_type`, `source_reference`, `metadata_review`).
- **Dictionaries (`dictionaries/`)**: 8 controlled CSV dictionaries (`courts`, `court_levels`, `jurisdictions`, `case_types`, `decision_types`, `document_types`, `metadata_statuses`, `field_aliases`).
- **Python Modules**: 6 extraction modules, 5 normalisation modules, 4 importer modules, 6 validation modules, 3 matching modules, 2 database modules + initial migration, 5 service modules, 1 Streamlit dashboard, 9 test suites.
- **Records Inspected / Imported**: 0 real corpus records (corpus not mounted in sandbox); 1 synthetic fixture (`examples/synthetic_judgment_metadata.json`) + synthetic test records verified end-to-end.
