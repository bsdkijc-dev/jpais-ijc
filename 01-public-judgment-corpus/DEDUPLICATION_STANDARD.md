# Deduplication Standard

Three-level duplicate detection implemented in `processing/duplicate_detector.py`:
1. **Level 1 — Exact Duplicate**: SHA-256 digest equality (`similarity_score = 1.0`).
2. **Level 2 — Filename & Metadata Similarity**: Normalised filename, `source_id`, `case_number`, `court_name`, `judgment_date`.
3. **Level 3 — Content Similarity**: 5-token shingle Jaccard similarity on extracted text with conservative threshold `>= 0.85`.

All matches are recorded in `duplicate_groups` and `duplicate_candidates` with `review_status = PENDING_HUMAN_REVIEW`. Suspected duplicates are never automatically deleted.
