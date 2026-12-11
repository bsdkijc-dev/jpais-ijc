# Source Evidence Standard (`SOURCE_EVIDENCE_STANDARD.md`)

Every substantive annotation must carry at least one `source_evidence` record containing:
- `document_id`
- `judgment_id`
- `page_number` (nullable if unavailable; never fabricated)
- `section_label`
- `paragraph_identifier` (nullable if unavailable)
- `start_character` & `end_character`
- `source_text` (exact verbatim substring)
- `source_text_hash` (SHA-256 hex digest of `source_text`)
- `passage_type`
- `extraction_method`
- `verification_status`
- `ocr_status` (`NATIVE_TEXT` | `OCR_DERIVED` | `UNKNOWN`) and `ocr_uncertainty_note` when `OCR_DERIVED`.

## Integrity Verification
`provenance_service.py` verifies:
1. `source_text` matches `document_text[start_character:end_character]` when full text is available.
2. `source_text_hash == sha256(source_text)`.
3. No fabricated page references (`page_number` must be `>= 1` if present, or `None` with explicit limitation).
