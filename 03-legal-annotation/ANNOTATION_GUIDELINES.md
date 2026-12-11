# Annotation Guidelines (`ANNOTATION_GUIDELINES.md`)

## 1. Grounding & Quoting Rules
1. Always extract the exact substring from the judgment into `source_text` and compute `source_text_hash` (SHA-256).
2. Never paraphrase `source_text`. Analytical summaries belong in `content.description` or `annotator_interpretation`.
3. If page numbers or paragraph identifiers are missing from the source document, set them to `null` and record `coordinate_limitation: "PAGE_OR_PARAGRAPH_UNAVAILABLE"`.
4. For OCR-derived passages, set `ocr_status: "OCR_DERIVED"` and document OCR uncertainty in `ocr_uncertainty_note`.

## 2. Handling Party Allegations vs. Court Findings
- Text introduced by *"Penggugat mendalilkan..."*, *"Pemohon menyatakan..."*, or *"Terdakwa berpendapat..."* must be classified as `PARTY_ALLEGATION` or `PARTY_SUBMISSION`, **never** `COURT_FINDING`.
- Text introduced by *"Menimbang, bahwa Majelis Hakim berpendapat..."* or *"Pengadilan menetapkan bahwa fakta hukum..."* may be classified as `JUDICIAL_REASONING` or `COURT_FINDING`.

## 3. Handling Statutory Citations
- Do not mark `court_relied_upon: true` merely because a statute appears in the header (*"Mengingat..."*) or in a party's submission. Only mark `true` when the court applies the provision in *Pertimbangan Hukum*.

## 4. Handling Domain Nuances
- **Religious Courts (`RELIGIOUS_COURT`):** Preserve *Kompilasi Hukum Islam (KHI)*, *munakahat*, and *waris* distinctions.
- **Administrative Courts (`ADMINISTRATIVE_COURT`):** Preserve *KTUN (Keputusan Tata Usaha Negara)* and *AAUPB* distinctions.
- **Tax Courts (`TAX_COURT`):** Preserve *SKP*, *keberatan*, and *banding pajak* distinctions.
- **Constitutional Court (`CONSTITUTIONAL_COURT`):** Preserve *legal standing*, *batu uji UUD 1945*, and *amar putusan* (*mengabulkan/menolak/tidak dapat diterima*).
