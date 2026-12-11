# EXTRACTION PROTOCOL

1. **Method A — PDF Text Extraction (`extraction/pdf_text_extractor.py`)**:
   - Extracts text per page using `pypdf`, computing SHA-256 hash and preserving `document_id`, `page_number`, `extraction_timestamp`, `extraction_tool`, `extraction_version`, and `error_status`.
2. **Method B — Pattern-Based Extraction**:
   - Modular regex extractors for case numbers (`case_number_extractor.py`), Indonesian judgment dates (`judgment_date_extractor.py`), court names (`court_extractor.py`), and legal references (`legal_reference_extractor.py`).
3. **Method C — OCR-Assisted Extraction**:
   - Image-only/scanned PDFs are flagged `SCANNED_NEEDS_OCR` / `PENDING_OCR`. Optional OCR callback produces derivative text only, never modifies the original PDF, and labels output `OCR_COMPLETED_MACHINE_GENERATED` with capped confidence requiring human validation.
4. **Method D — Legacy Metadata Import (`importers/`)**:
   - Read-only inspection via `legacy_workbook_inspector.py` before any mapping or import.
