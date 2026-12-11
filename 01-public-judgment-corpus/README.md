# JPAIS-IJC Public Judgment Corpus (`01-public-judgment-corpus`)

**Agent ID:** `JPAIS-IJC-CORPUS-002`  
**Schema Version:** `1.0.0`  
**Governance Status:** `PENDING_GOVERNANCE_APPROVAL` (`00-governance-and-standards/` is not yet present in the repository).

## Overview
Local-first, source-grounded, privacy-aware, auditable, and reproducible public court judgment corpus infrastructure for the Indonesian Judicial College (`jpais-ijc`) ecosystem.

## Core Capabilities
- **Official Source Registry (`source_registry/`, `validation/validate_sources.py`)**: Independent registration and access-condition tracking for Indonesian judicial repositories with strict separation between unverified and approved sources.
- **Controlled Acquisition (`collectors/`)**: Manual registration (`manual_registration.py`), non-overwriting local PDF import (`local_file_importer.py`), and domain-allowlisted, dry-run-default automated collection (`approved_source_collector.py`).
- **Integrity, Versioning & Provenance (`processing/`, `services/`)**: Reproducible SHA-256 hashing (`hash_documents.py`), read-only PDF inspection (`pdf_inspector.py`), 3-level duplicate detection (`duplicate_detector.py`), immutable original storage, and linked document versioning.
- **Privacy & Release Gates (`processing/privacy_risk_scanner.py`, `services/release_gate.py`)**: Preliminary Indonesian PII and sensitive-case screening, mandatory human review gates, quarantine isolation, and controlled exports (`CSV`, `JSON`, `JSONL`, `SQLite`, `DuckDB`-compatible SQL) with cryptographic manifests.
- **Relational Registry (`database/schema.sql`)**: 17-table SQLite schema with enforced foreign keys, controlled status constraints, and immutable `audit_logs`.

## Quickstart
```bash
python3 -m pytest
```

## Governance Notice
Because upstream `00-governance-and-standards/` (`GOV-001`) has not been completed, all production collection and public release decisions carry `PENDING_GOVERNANCE_APPROVAL`. All demonstrations and tests in this repository use `S0_SYNTHETIC` fixtures.
