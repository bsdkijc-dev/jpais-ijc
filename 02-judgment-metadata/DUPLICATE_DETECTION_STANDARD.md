# DUPLICATE DETECTION STANDARD

Implemented in `matching/`:
- **Exact Matching (`exact_match.py`)**:
  1. Exact `source_identifier`
  2. Exact `source_document_hash`
  3. Exact `case_number_normalised` + `court_name_normalised` + `judgment_date`
  4. Exact `case_number_normalised` + `court_name_normalised` (flagged ambiguous if dates differ/missing)
- **Fuzzy Matching (`fuzzy_match.py`)**:
  5. Fuzzy `document_title` similarity
  6. Composite field similarity (`case_number_original` + `court_name_original`)
- **Merge Safeguards (`duplicate_review.py`)**:
  - A duplicate candidate is **not** automatically a duplicate.
  - All source references are preserved in `provenance.additional_source_references` upon merge.
  - Ambiguous merges require a documented human `reviewer_role` and `decision_note`.
