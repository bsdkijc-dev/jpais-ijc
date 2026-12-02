# Legal Annotation Evaluation

> **[SYNTHETIC BENCHMARK RESULT]** — Generated using synthetic test fixtures. Does **not** represent real Indonesian court judgments or real-world judicial performance.

## 1. Evaluation Scope
Independent evaluation of the `annotation` component under JPAIS-IJC.

## 2. Dataset & Version
- Dataset ID: `DS-SYNTH-BENCH-001` (v`1.0.0`), `is_synthetic=True`

## 3. Methodology
Executed `annotation` evaluator with adapter_mode=`synthetic_placeholder`.

## 4. Metrics
| Metric | Value |
|---|---|
| `annotation_accuracy` | `0.6` |
| `annotation_macro_f1` | `0.4286` |
| `annotation_micro_f1` | `0.6` |
| `cohens_kappa` | `0.75` |
| `unsupported_annotation_rate` | `0.2` |
| `unverified_ai_promotion_attempts` | `1.0` |

## 5. Results
Evaluated 5 annotations: macro_f1=0.4286, kappa=0.75.

## 6. Identified Errors
- **[HIGH] `ANNOTATION_ROLE_CONFUSION`** (SYN-ANN-001): Role confusion on SYN-ANN-001: gold=PARTY_ALLEGATION, pred=COURT_ESTABLISHED_FACT.
- **[HIGH] `ANNOTATION_ROLE_CONFUSION`** (SYN-ANN-002): Role confusion on SYN-ANN-002: gold=EVIDENTIARY_MATERIAL, pred=JUDICIAL_REASONING.
- **[HIGH] `ANNOTATION_UNSUPPORTED_PROVISION`** (SYN-ANN-003): Annotation on SYN-ANN-003 is not supported by source passage.
- **[CRITICAL] `GOVERNANCE_UNVERIFIED_AI_GOLD`** (SYN-ANN-005): Blocked attempt to treat unverified AI annotation SYN-ANN-005 as gold truth.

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
