# Collection Protocol

## Supported Acquisition Methods
1. **Method A — Manual Registration (`collectors/manual_registration.py`)**: Operator registers an existing document and its source provenance.
2. **Method B — Local File Import (`collectors/local_file_importer.py`)**: Imports local PDFs after verifying `.pdf` extension and `%PDF-` signature, computing SHA-256, preserving original filenames, and checking for exact duplicates without overwriting existing files.
3. **Method C — Approved Source Collector (`collectors/approved_source_collector.py`)**: Defaults to `dry_run=True`. Requires `APPROVED_FOR_AUTOMATED_ACCESS`, an active `collection_permissions` record with `approved_by`, domain allowlist match, and conservative rate limits (`>= 1.0s`).

## Prohibited Actions
- No CAPTCHA, authentication, or WAF (`HTTP 403` / `429`) bypass.
- No collection outside approved source scope.
