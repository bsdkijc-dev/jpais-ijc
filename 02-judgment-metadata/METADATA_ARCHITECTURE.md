# METADATA ARCHITECTURE

## Pipeline Flow
1. **Eligible Judgment Corpus** -> **Document and Source Registry** (`source_references`)
2. **Text Extraction** (`extraction/pdf_text_extractor.py`) -> page-level text + SHA-256 hash
3. **Metadata Candidate Extraction** (`extraction/metadata_candidate_extractor.py`) -> candidate fields + `field_provenance`
4. **Field Normalisation** (`normalisation/`) -> deterministic normalised values preserving originals
5. **Schema Validation** (`validation/`) -> JSON Schema + cross-field & source checks
6. **Confidence & Completeness Assessment** (`services/confidence_service.py`, `validation/validate_completeness.py`)
7. **Duplicate Detection** (`matching/`) -> exact & fuzzy candidate flagging
8. **Human Verification** (`services/review_service.py`) -> non-overwriting `metadata_reviews` & `metadata_fields`
9. **Approved Metadata Registry** (`database/schema.sql`, `services/metadata_registry.py`)
10. **Controlled Metadata Export** (`services/export_service.py`) -> `CSV`, `JSON`, `JSONL`, `SQLite`, `DuckDB` + manifests

## Provenance & Epistemic Distinction
Every field distinguishes:
1. Data explicitly present in the source
2. Data extracted automatically (`UNVERIFIED_MACHINE`)
3. Data normalised deterministically (`NORMALISED_DETERMINISTIC`)
4. Data inferred by a model (`INFERRED_MODEL`)
5. Data manually verified (`HUMAN_VERIFIED`)
6. Data unavailable or unknown (`UNAVAILABLE` / `null`)

## Governance Dependency Note
Upstream institutional standards in `00-governance-and-standards/` were not found in this workspace; all institutional policy bindings are marked `PENDING_GOVERNANCE_APPROVAL`.
