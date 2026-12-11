# Document Integrity Standard

- Cryptographic hashing uses SHA-256 (`processing/hash_documents.py`) on raw original bytes.
- Integrity statuses: `NOT_CHECKED`, `VALID`, `INVALID`, `CORRUPTED`, `DUPLICATE`, `QUARANTINED`.
- Original files in `storage/originals/` are immutable.
- If a file's SHA-256 changes or a derivative (OCR, redaction) is produced, a linked `document_versions` record is created referencing `previous_version_id`; the original record is never silently replaced.
- All integrity checks are logged in `integrity_checks` and `audit_logs`.
