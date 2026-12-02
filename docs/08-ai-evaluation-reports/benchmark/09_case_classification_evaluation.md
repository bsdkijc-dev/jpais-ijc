# Case Classification Evaluation

> **[SYNTHETIC BENCHMARK RESULT]** — Generated using synthetic test fixtures. Does **not** represent real Indonesian court judgments or real-world judicial performance.

## 1. Evaluation Scope
Independent evaluation of the `classification` component under JPAIS-IJC.

## 2. Dataset & Version
- Dataset ID: `DS-SYNTH-BENCH-001` (v`1.0.0`), `is_synthetic=True`

## 3. Methodology
Executed `classification` evaluator with adapter_mode=`synthetic_placeholder`.

## 4. Metrics
| Metric | Value |
|---|---|
| `accuracy` | `0.75` |
| `ece` | `0.215` |
| `exact_subset_accuracy` | `0.75` |
| `imbalance_ratio` | `3.0` |
| `macro_f1` | `0.3333` |
| `micro_f1` | `0.75` |
| `multilabel_f1` | `0.75` |
| `multilabel_precision` | `0.75` |
| `multilabel_recall` | `0.75` |
| `weighted_f1` | `0.75` |

## 5. Results
Evaluated 4 classification cases: macro_f1=0.3333, multilabel_f1=0.75.

## 6. Identified Errors
- **[MEDIUM] `CLASSIFICATION_MISCLASSIFICATION`** (SYN-CLS-002): Misclassification on SYN-CLS-002: true=MILITER, pred=PIDANA.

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
