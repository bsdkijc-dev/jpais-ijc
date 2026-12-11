# DUPLICATE REPORT

**Report Date:** 2026-12-11  
**Module:** `matching/` (`exact_match.py`, `fuzzy_match.py`, `duplicate_review.py`)

## Capabilities Implemented & Tested
- Exact `source_identifier` matching (`test_duplicate_source_identifier`: **PASS**).
- Exact `source_document_hash` matching.
- Exact `case_number_normalised` + `court_name_normalised` + `judgment_date` matching (`test_duplicate_case_candidate`: **PASS**).
- Fuzzy title and composite field matching (`test_fuzzy_match_ambiguity_and_human_decision_required`: **PASS**).
- Ambiguous merge protection: `merge_duplicate_records()` raises `ValueError` unless a documented `reviewer_role` and `decision_note` are provided, and preserves secondary `source_identifier` / `source_document_id` in `provenance.additional_source_references`.

## Real Corpus Duplicate Candidates
- 0 real corpus records present in sandbox; run `find_exact_duplicates` and `find_fuzzy_duplicates` on the Dell Precision 7540 after corpus ingestion.
