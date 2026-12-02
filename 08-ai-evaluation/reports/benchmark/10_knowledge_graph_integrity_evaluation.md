# Knowledge Graph Integrity Evaluation

> **[SYNTHETIC BENCHMARK RESULT]** — Generated using synthetic test fixtures. Does **not** represent real Indonesian court judgments or real-world judicial performance.

## 1. Evaluation Scope
Independent evaluation of the `knowledge_graph` component under JPAIS-IJC.

## 2. Dataset & Version
- Dataset ID: `DS-SYNTH-BENCH-001` (v`1.0.0`), `is_synthetic=True`

## 3. Methodology
Executed `knowledge_graph` evaluator with adapter_mode=`synthetic_placeholder`.

## 4. Metrics
| Metric | Value |
|---|---|
| `duplicate_node_rate` | `0.0` |
| `invalid_edge_rate` | `0.3333` |
| `node_integrity_rate` | `1.0` |
| `orphan_node_rate` | `0.25` |
| `provenance_coverage` | `0.7143` |
| `relationship_integrity_rate` | `0.6667` |

## 5. Results
Evaluated 4 nodes & 3 edges: node_integrity=1.0, edge_integrity=0.6667.

## 6. Identified Errors
- **[HIGH] `KG_BROKEN_REFERENCE`** (E-002): Edge E-002 references missing node (KG-CASE-001 -> KG-CASE-MISSING).
- **[HIGH] `KG_MISSING_PROVENANCE`** (E-003): Edge E-003 lacks source provenance.
- **[CRITICAL] `KG_UNSUPPORTED_PRECEDENT_INFERENCE`** (E-003): Edge E-003 asserts BINDING_PRECEDENT_OVER without legal authority basis.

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
