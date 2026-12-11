# EXTRACTION QUALITY REPORT

**Report Date:** 2026-12-11  
**Extraction Engine:** `pypdf` 7.2.0 + modular pattern extractors (`extraction/`)

## Tested Extraction Scenarios (Actual Execution)
1. **Digital Synthetic Judgment PDF (`test_synthetic_pdf_end_to_end_extraction_and_validation`)**: **PASS** — Extracted case number (`555/Pdt.G/2024/PN Jkt.Pst`), court (`Pengadilan Negeri Jakarta Pusat`), Indonesian date (`10 September 2024` -> `2024-09-10`), legislation reference (`Undang-Undang Nomor 48 Tahun 2009`), and page-1 provenance.
2. **Corrupted PDF (`test_corrupted_pdf_extraction`)**: **PASS** — Gracefully returned `extraction_status = FAILED` with error message, no crash.
3. **Empty PDF (`test_empty_pdf_text_extraction`)**: **PASS** — Returned `extraction_status = EMPTY`.
4. **Scanned/Image-Only PDF (`test_scanned_pdf_detection`)**: **PASS** — Returned `extraction_status = SCANNED_NEEDS_OCR` and `OCR_status = PENDING_OCR` without modifying the PDF.

## Known Limitations
- Real-world Indonesian court PDFs vary across historical eras and court levels; pattern coverage should be benchmarked against `01-public-judgment-corpus/` on the Dell Precision 7540 once mounted.
