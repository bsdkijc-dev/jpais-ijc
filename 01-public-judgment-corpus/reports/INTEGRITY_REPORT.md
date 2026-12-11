# Integrity Report

**Status:** `PASS` (all cryptographic and PDF inspection checks verified on `S0_SYNTHETIC` fixtures)

## Integrity & PDF Inspection Results
- **Valid PDFs (`TEXT_PDF`):** 3 / 3 (100.0%) in synthetic demonstration run.
- **Corrupted Documents:** 0 in registered corpus (corrupted/truncated/encrypted PDFs verified as rejected in `tests/test_pdf_validation.py`).
- **SHA-256 Reproducibility:** Verified (`tests/test_hash_integrity.py`).
- **Original File Immutability:** Verified byte-for-byte after inspection, privacy scanning, and integrity verification.
- **Duplicate Detection:** 0 exact SHA-256 duplicates in demo run; 1 Level-3/metadata similarity candidate flagged (`PENDING_HUMAN_REVIEW`) with 0 automatic deletions.
