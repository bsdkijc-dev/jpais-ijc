# Sovereign Legal Memory Retrieval Evaluation

> **[SYNTHETIC BENCHMARK RESULT]** — Generated using synthetic test fixtures. Does **not** represent real Indonesian court judgments or real-world judicial performance.

## 1. Evaluation Scope
Independent evaluation of the `retrieval` component under JPAIS-IJC.

## 2. Dataset & Version
- Dataset ID: `DS-SYNTH-BENCH-001` (v`1.0.0`), `is_synthetic=True`

## 3. Methodology
Executed `retrieval` evaluator with adapter_mode=`sqlite_fts5_bm25`.

## 4. Metrics
| Metric | Value |
|---|---|
| `avg_latency_ms` | `16.233` |
| `duplicate_retrieval_rate` | `0.0` |
| `map` | `0.6667` |
| `mrr` | `0.6667` |
| `ndcg_at_k` | `0.754` |
| `precision_at_k` | `0.5` |
| `provenance_completeness` | `1.0` |
| `recall_at_k` | `1.0` |
| `temporal_correctness` | `0.6667` |

## 5. Results
Evaluated 3 retrieval queries: MRR=0.6667, NDCG@5=0.754, avg_latency=16.233ms.

## 6. Identified Errors
- **[HIGH] `RETRIEVAL_TEMPORAL_MISMATCH`** (SYN-RET-003): Temporal mismatch in retrieval results for SYN-RET-003.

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
