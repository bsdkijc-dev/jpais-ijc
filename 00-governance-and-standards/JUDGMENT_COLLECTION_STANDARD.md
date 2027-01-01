# JPAIS-IJC Judgment Collection Standard

- **Document ID**: `STD-JC-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Data Steward (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Establishes lawful, respectful, and traceable procedures for collecting public court judgments without fabrication or unauthorised scraping.

## 2. Scope

Applies to all collection scripts, manual downloads, and ingestion pipelines targeting public judicial portals.

## 3. Definitions

- **Source Document Hash**: Cryptographic SHA-256 digest computed immediately upon retrieval of the original document.
- **Collection Assessment**: Pre-ingestion check of source legality, terms of use, and technical rate limits.

## 4. Responsibilities

- **Data Steward** (`TO_BE_ASSIGNED`): Registers sources and computes source hashes.
- **Legal and Compliance Reviewer** (`TO_BE_ASSIGNED`): Verifies public-interest legality and terms compliance.
- **Technical Administrator** (`TO_BE_ASSIGNED`): Enforces rate limiting and local storage.

## 5. Requirements

1. **No Fabricated Judgments**: Synthetic test records must be labelled `S0` and never mixed with real court records.
2. **Default `P1` Hold**: All newly collected public judgments enter as `P1` (Public Source, Review Required).
3. **Mandatory Provenance Capture**: Every collected file must record `source_url`, `retrieval_timestamp`, and `source_document_hash` (SHA-256).
4. **Respectful Acquisition**: Obey rate limits, identify user-agent transparently, and avoid disrupting court infrastructure.

## 6. Workflow

Source Identification -> Legal/Terms Check -> Polite Local Retrieval -> SHA-256 Hashing -> `P1` Quarantine Storage -> Metadata Extraction.

## 7. Control Mechanisms

- `schemas/judgment_metadata.schema.json` requires `source_url`, `source_document_hash`, and `provenance_reference`.
- `validation/validate_provenance.py` verifies hash format and provenance linkage.

## 8. Evidence Requirements

Collection log, SHA-256 checksums, and provenance record (`schemas/provenance.schema.json`).

## 9. Exceptions

Offline archival transfers require documented chain-of-custody and Legal/Compliance Reviewer sign-off.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial Judgment Collection Standard | `JPAIS-IJC-GOV-001` |
