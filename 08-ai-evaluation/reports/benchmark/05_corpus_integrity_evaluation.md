# Corpus Integrity Evaluation

> **[SYNTHETIC BENCHMARK RESULT]** — Generated using synthetic test fixtures. Does **not** represent real Indonesian court judgments or real-world judicial performance.

## 1. Evaluation Scope
Independent evaluation of the `corpus` component under JPAIS-IJC.

## 2. Dataset & Version
- Dataset ID: `DS-SYNTH-BENCH-001` (v`1.0.0`), `is_synthetic=True`

## 3. Methodology
Executed `corpus` evaluator with adapter_mode=`synthetic_placeholder`.

## 4. Metrics
| Metric | Value |
|---|---|
| `duplicate_candidates` | `1.0` |
| `invalid_documents` | `3.0` |
| `missing_metadata_count` | `2.0` |
| `provenance_coverage` | `0.8333` |
| `total_documents` | `6.0` |
| `unresolved_privacy_flags` | `0.0` |
| `valid_document_rate` | `0.5` |
| `valid_documents` | `3.0` |

## 5. Results
Evaluated 6 corpus documents: 3 valid, 3 invalid, 1 duplicates.

## 6. Identified Errors
- **[MEDIUM] `CORPUS_DUPLICATE_DOCUMENT`** (SYN-CORP-002): Duplicate document detected: SYN-CORP-002
- **[HIGH] `CORPUS_MISSING_PROVENANCE`** (SYN-CORP-003): Incomplete provenance for SYN-CORP-003
- **[HIGH] `CORPUS_INTEGRITY_FAILURE`** (SYN-CORP-003): Document SYN-CORP-003 failed readability (False) or SHA-256 check (False).
- **[HIGH] `CORPUS_INTEGRITY_FAILURE`** (SYN-CORP-004): Document SYN-CORP-004 failed readability (True) or SHA-256 check (False).
- **[HIGH] `CORPUS_INTEGRITY_FAILURE`** (SYN-CORP-005): Document SYN-CORP-005 failed readability (False) or SHA-256 check (True).

## 7. Limitations
- Upstream modules 001-008 were not mounted in this environment; evaluated via local adapters/synthetic fixtures.
- Automated checks are decision-support only and do not establish legal correctness.

## 8. Unresolved Risks
- Unverified AI outputs must not be promoted to gold-standard ground truth.
- Human privacy and legal review remain mandatory before any internal or public release.

## 9. Human Review Requirements
- Reviewer Status: `UNDER_REVIEW`
- Authorised human review (`REV-*`) is required before `APPROVED_FOR_INTERNAL_USE` or `APPROVED_FOR_PUBLIC_RELEASE`.

## 10. Reproducibility Information
- `evaluation_run_id`: `RUN-0afc83cefb44`
- `benchmark_id`: `BM-JPAIS-SYNTH-V1` (`v1.0.0`)
- `configuration_hash`: `21d1ff4c922e9f77be90b2efd4c0e7f8116c94994ee7e8ac9381fda7a006361d`
- `random_seed`: `42`
- `execution_timestamp`: `2026-12-02T08:23:54Z`
- `run_status`: `COMPLETED`
