# JPAIS-IJC Metadata Standard

- **Document ID**: `STD-MD-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Data Steward (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Defines mandatory metadata fields, formats, and verification rules for datasets and court judgments in JPAIS-IJC.

## 2. Scope

Applies to all dataset registrations (`schemas/dataset.schema.json`) and judgment metadata records (`schemas/judgment_metadata.schema.json`).

## 3. Definitions

- **Canonical Identifier**: Globally unique, deterministic ID (e.g., `SYN-JDG-0001` for synthetic, `DS-IJC-0001` for datasets).
- **Verification Status**: Indicates whether metadata has been machine-extracted only or human-verified.

## 4. Responsibilities

- **Data Steward** (`TO_BE_ASSIGNED`): Ensures completeness and uniqueness of all metadata records.
- **Independent Quality Reviewer** (`TO_BE_ASSIGNED`): Audits metadata accuracy against source documents.

## 5. Requirements

1. **Mandatory Dataset Fields**: `dataset_id`, `dataset_name`, `description`, `domain`, `source`, `source_url`, `collection_date`, `owner_role`, `steward_role`, `classification`, `legal_review_status`, `privacy_review_status`, `quality_status`, `publication_status`, `version`, `provenance_reference`, `approval_reference`.
2. **Mandatory Judgment Fields**: `judgment_id`, `source_identifier`, `court_name`, `jurisdiction`, `case_number`, `judgment_date`, `case_type`, `source_url`, `source_document_hash`, `extraction_method`, `classification`, `verification_status`, `provenance_reference`.
3. **ISO Formats**: Dates in `YYYY-MM-DD`; timestamps in ISO 8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`); hashes as 64-character lowercase SHA-256 hex.
4. **No Duplicates**: `dataset_id` and `judgment_id` must be unique across registries.

## 6. Workflow

Extraction -> Schema Validation (`validate_schemas.py`) -> Duplicate Check (`validate_dataset_registry.py`) -> Human Verification -> Registry Commit.

## 7. Control Mechanisms

JSON Schema enforcement and automated uniqueness checks in `validation/`.

## 8. Evidence Requirements

Passing schema validation report and `verification_status` audit trail.

## 9. Exceptions

Missing historical court dates must be explicitly marked `UNKNOWN` in secondary notes rather than fabricated; primary schema requires valid ISO date or documented exception.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Metadata Standard | `JPAIS-IJC-GOV-001` |
