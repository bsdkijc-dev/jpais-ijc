# Corpus Architecture

## Pipeline Flow
Official Judicial Sources -> Source Registry -> Collection Assessment -> Controlled Acquisition -> Original Document Vault (`storage/originals/`) -> Integrity & Hash Verification -> Duplicate Detection -> Privacy & Risk Screening (`storage/quarantine/` if flagged) -> Corpus Quality Assurance -> Human Review -> Approved Corpus Registry (`database/corpus.db`) -> Metadata Extraction (`02-judgment-metadata`, Agent 003) -> Legal Annotation (`03-legal-annotation`, Agent 004).

## Storage Separation
1. `storage/originals/`: Immutable source documents; never modified or overwritten.
2. `storage/processing/`: Working copies, OCR outputs, and extracted text derivatives.
3. `storage/quarantine/`: Flagged, corrupted, or potentially sensitive documents awaiting human review.
4. `storage/approved/`: Verified release-eligible derivatives.
5. `storage/exports/`: Controlled export packages (`CSV`, `JSON`, `JSONL`, `SQLite`, `DuckDB` SQL) and manifests.
