# Metadata Extraction Evaluation

> **[SYNTHETIC BENCHMARK RESULT]** — Generated using synthetic test fixtures. Does **not** represent real Indonesian court judgments or real-world judicial performance.

## 1. Evaluation Scope
Independent evaluation of the `metadata` component under JPAIS-IJC.

## 2. Dataset & Version
- Dataset ID: `DS-SYNTH-BENCH-001` (v`1.0.0`), `is_synthetic=True`

## 3. Methodology
Executed `metadata` evaluator with adapter_mode=`synthetic_placeholder`.

## 4. Metrics
| Metric | Value |
|---|---|
| `exact_match_accuracy` | `0.25` |
| `field_f1` | `0.8936` |
| `field_precision` | `0.913` |
| `field_recall` | `0.875` |
| `missing_field_rate` | `0.0417` |
| `normalisation_accuracy` | `0.75` |
| `provenance_coverage` | `1.0` |

## 5. Results
Evaluated 4 metadata records: exact-match=0.25, field_f1=0.8936.

## 6. Identified Errors
- **[MEDIUM] `METADATA_FIELD_MISMATCH`** (SYN-META-002): Field 'judgment_date' mismatch on SYN-META-002: expected '2025-05-10', got None.
- **[MEDIUM] `METADATA_FIELD_MISMATCH`** (SYN-META-003): Field 'court_name' mismatch on SYN-META-003: expected 'Pengadilan Tata Usaha Negara Jakarta', got 'Pengadilan Jakarta'.
- **[MEDIUM] `METADATA_FIELD_MISMATCH`** (SYN-META-004): Field 'case_number' mismatch on SYN-META-004: expected '205 K/Ag/2025', got '205/K-AG/25'.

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
