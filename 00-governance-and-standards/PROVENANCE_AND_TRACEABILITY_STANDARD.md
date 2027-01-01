# JPAIS-IJC Provenance and Traceability Standard

- **Document ID**: `STD-PT-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Data Steward (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Guarantees end-to-end cryptographic and operational lineage for every dataset, judgment, annotation, and AI output in JPAIS-IJC.

## 2. Scope

Applies to all ingested sources, intermediate transformations, derived datasets, and `07-sovereign-legal-memory/` records.

## 3. Definitions

- **Provenance Record**: Structured JSON/YAML object conforming to `schemas/provenance.schema.json` linking source, hash, retrieval timestamp, processing version, and transformation history.

## 4. Responsibilities

- **Data Steward** (`TO_BE_ASSIGNED`): Maintains provenance records and verifies reference integrity.
- **Technical Administrator** (`TO_BE_ASSIGNED`): Automates hash computation and audit logging.

## 5. Requirements

1. **Mandatory Fields**: `provenance_id`, `source_id`, `source_url`, `source_hash` (64-char SHA-256 hex), `retrieval_timestamp`, `processing_method`, `processing_version`, `transformation_history`, `dataset_version`, `verification_status`.
2. **Broken Link Prohibition**: No dataset, judgment, or annotation may pass validation with a missing or unresolved `provenance_reference`.
3. **Immutable History**: `transformation_history` must append steps chronologically without deleting prior entries.

## 6. Workflow

Source Capture -> Compute SHA-256 -> Create Provenance Record -> Append Transformation Steps -> Validate (`validate_provenance.py`).

## 7. Control Mechanisms

`validation/validate_provenance.py` verifies schema compliance, SHA-256 format, non-empty transformation history, and cross-file `provenance_reference` resolution.

## 8. Evidence Requirements

Validated provenance JSON files and checksum verification logs.

## 9. Exceptions

None for `P0` or `S0` published datasets.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial Provenance and Traceability Standard | `JPAIS-IJC-GOV-001` |
