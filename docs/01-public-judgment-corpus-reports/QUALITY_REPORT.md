# Corpus Quality Report

**Status:** `PASS WITH LIMITATIONS` (`S0_SYNTHETIC` demonstration metrics; `PENDING_GOVERNANCE_APPROVAL`)

## Stage Separation Metrics (Synthetic Demo Run)
| Stage Indicator | Count | Notes |
| :--- | :---: | :--- |
| Total Registered | 3 | All `is_synthetic = 1` (`S0_SYNTHETIC`) |
| Technically Valid | 3 | Valid `%PDF-` signature, readable, non-corrupted |
| Metadata Verified | 3 | Verified against synthetic fixture metadata |
| Privacy Reviewed | 3 | 1 `REVIEWED_RESTRICTED`, 2 `REVIEWED_ELIGIBLE_FOR_NEXT_GATE` |
| Human Reviewed | 2 | `REV-*` records logged in `human_review_records` |
| Eligible for Next Stage (`Agent 003`) | 2 | `ELIGIBLE_FOR_METADATA_EXTRACTION` |
| Approved for Public Publication | 0 | Held at `PENDING_GOVERNANCE_APPROVAL` |

## Quality Rates
- Valid PDF percentage: `100.0%`
- Corrupted document count: `0`
- Exact duplicate count: `0`
- Potential duplicate count: `1` (retained for human review)
- Missing source / missing provenance count: `0` / `0`
- Privacy screening coverage: `100.0%`
- Human review completion: `66.67%` (2 of 3; 1 restricted)
