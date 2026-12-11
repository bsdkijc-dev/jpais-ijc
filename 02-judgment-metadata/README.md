# JPAIS-IJC Judgment Metadata Intelligence & Engineering System (`02-judgment-metadata`)

**Agent ID:** `JPAIS-IJC-META-003`  
**Schema Version:** `1.0.0`  
**Governance Status:** `PENDING_GOVERNANCE_APPROVAL` (upstream `00-governance-and-standards/` and `01-public-judgment-corpus/` were not present in the execution workspace).

## Overview
Local-first, source-grounded, version-controlled, privacy-aware judicial judgment metadata extraction, normalisation, validation, human verification, duplicate detection, and controlled export system for the Indonesia Judicial Corpus (JPAIS-IJC).

## Key Capabilities
- **Extraction (`extraction/`)**: Page-level PDF text extraction (`pypdf`), scanned PDF detection, optional OCR hook (never modifies original PDFs), and configurable Indonesian pattern extractors.
- **Normalisation (`normalisation/`)**: Deterministic normalisation for case numbers, Indonesian/ISO dates, dictionary-backed court names (including historical courts), and controlled case types (`UNMAPPED` fallback).
- **Legacy Migration (`importers/`)**: Non-destructive `legacy_workbook_inspector.py`, explicit `import_mapping.py` with ambiguity rejection, and manifested CSV/Excel importers.
- **Validation & Matching (`validation/`, `matching/`)**: JSON Schema validation (`Draft 2020-12`), schema version checks, provenance completeness, exact and fuzzy duplicate detection, and source-preserving merges.
- **Registry & Workflow (`database/`, `services/`)**: 15-table SQLite registry (`schema.sql`), non-overwriting human verification workflow (`machine_value` vs `verified_value`), advisory confidence scoring, and controlled exports (`CSV`, `JSON`, `JSONL`, `SQLite`, `DuckDB`) with classification enforcement.
- **Dashboard (`dashboard/app.py`)**: Optional local Streamlit quality monitor.

## Quickstart
```bash
pytest
streamlit run dashboard/app.py
```
