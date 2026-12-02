# Error Analysis Report

> **[SYNTHETIC BENCHMARK RESULT]** — Generated using synthetic test fixtures. Does **not** represent real Indonesian court judgments or real-world judicial performance.

## 1. Evaluation Scope
Aggregated error categories and severities.

## 2. Dataset & Version
- Dataset ID: `DS-SYNTH-BENCH-001` (v`1.0.0`), `is_synthetic=True`

## 3. Methodology
Automated SQLite + Python verification.

## 4. Metrics
| Metric | Value |
|---|---|
| `MEDIUM` | `6` |
| `HIGH` | `14` |
| `CRITICAL` | `5` |

## 5. Results
Total errors logged: 25.

## 6. Identified Errors
- **[MEDIUM] `CLASSIFICATION_MISCLASSIFICATION`** (SYN-CLS-002): Misclassification on SYN-CLS-002: true=MILITER, pred=PIDANA.
- **[MEDIUM] `CORPUS_DUPLICATE_DOCUMENT`** (SYN-CORP-002): Duplicate document detected: SYN-CORP-002
- **[MEDIUM] `METADATA_FIELD_MISMATCH`** (SYN-META-002): Field 'judgment_date' mismatch on SYN-META-002: expected '2025-05-10', got None.
- **[MEDIUM] `METADATA_FIELD_MISMATCH`** (SYN-META-003): Field 'court_name' mismatch on SYN-META-003: expected 'Pengadilan Tata Usaha Negara Jakarta', got 'Pengadilan Jakarta'.
- **[MEDIUM] `METADATA_FIELD_MISMATCH`** (SYN-META-004): Field 'case_number' mismatch on SYN-META-004: expected '205 K/Ag/2025', got '205/K-AG/25'.
- **[MEDIUM] `TAXONOMY_DEPRECATED_CONCEPT`** (SYN-TAX-002): Deprecated concept used on SYN-TAX-002: TAX-PIDANA-ITE-2008-DEPRECATED.
- **[HIGH] `ANNOTATION_ROLE_CONFUSION`** (SYN-ANN-001): Role confusion on SYN-ANN-001: gold=PARTY_ALLEGATION, pred=COURT_ESTABLISHED_FACT.
- **[HIGH] `ANNOTATION_ROLE_CONFUSION`** (SYN-ANN-002): Role confusion on SYN-ANN-002: gold=EVIDENTIARY_MATERIAL, pred=JUDICIAL_REASONING.
- **[HIGH] `ANNOTATION_UNSUPPORTED_PROVISION`** (SYN-ANN-003): Annotation on SYN-ANN-003 is not supported by source passage.
- **[HIGH] `GROUNDING_WRONG_CITATION`** (SYN-GRD-001): Claim SYN-GRD-001 cites invalid/wrong passage SYN-CORP-001#p99.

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
