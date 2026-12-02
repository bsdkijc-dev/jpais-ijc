# Repository Audit, Integration Assessment & Implementation Plan

- **Generated**: 2026-12-02T07:18:00Z (UTC)
- **Target Module**: `jpais-ijc/08-ai-evaluation/` (Micro-Agent 009)
- **Execution Environment**: Linux Sandbox VM (`Python 3.11.2`, `pytest 9.2.0`, `git`, `sqlite3`, `duckdb 2.0.1`, `pandas 2.2.3`, `numpy 2.1.3`, `scipy 1.15.2`, `pydantic 1.10.4`, `PyYAML 6.0`, `matplotlib 3.10.1`, `pypdf 6.21.4`)

---

## A. Repository Audit

### 1. Observed Filesystem State
An inspection of `/working_dir/` in the build environment found:
- `/working_dir/c_c2b140379d05de5d/` (current workspace): Initially empty; now hosts `jpais-ijc/08-ai-evaluation/`.
- `/working_dir/c_49bd8425b32ad079/jpais-ijc/09-judicial-transparency/`: Implemented module for Micro-Agent 010 (read-only reference for conventions, lifecycle states, and schema alignment).
- `/working_dir/c_9824d4c406f9c62c/jpais-ijc/research-workstreams/brin-contempt-of-court-2026/`: Research workstream directory.

### 2. Status of Preceding & Sibling Micro-Agents (001–010)
| Directory | Agent | Status in Build Environment | Notes |
|---|---|---|---|
| `00-governance-and-standards/` | Agent 001 | **NOT PRESENT** | Replaced by self-contained `governance/` policies aligned with JPAIS-IJC standards. |
| `01-public-judgment-corpus/` | Agent 002 | **NOT PRESENT** | Adapter interface + synthetic corpus fixture created. |
| `02-judgment-metadata/` | Agent 003 | **NOT PRESENT** | Adapter interface + synthetic metadata fixture created. |
| `03-legal-annotation/` | Agent 004 | **NOT PRESENT** | Adapter interface + synthetic annotation fixture created. |
| `04-legal-taxonomy/` | Agent 005 | **NOT PRESENT** | Adapter interface + synthetic taxonomy fixture created. |
| `05-case-classification/` | Agent 006 | **NOT PRESENT** | Adapter interface + synthetic classification fixture created. |
| `06-legal-knowledge-graph/` | Agent 007 | **NOT PRESENT** | Adapter interface + synthetic graph fixture created (no live Neo4j). |
| `07-sovereign-legal-memory/` | Agent 008 | **NOT PRESENT** | Adapter interface + local SQLite FTS5/BM25 synthetic retrieval fixture created (no live Qdrant). |
| `08-ai-evaluation/` | Agent 009 | **IMPLEMENTING NOW** | Current target directory. |
| `09-judicial-transparency/` | Agent 010 | **PRESENT (Sibling)** | Read-only inspected; defines 9-stage publication gate and Agent 009 integration contract. |
| `10-synthetic-test-datasets/` | Datasets | **NOT PRESENT** | Local `datasets/synthetic/` suite generated inside `08-ai-evaluation/`. |

### 3. Dependency & Environment Audit
- **Available**: `sqlite3` (stdlib), `duckdb 2.0.1`, `pandas 2.2.3`, `numpy 2.1.3`, `scipy 1.15.2`, `pydantic 1.10.4`, `PyYAML 6.0`, `matplotlib 3.10.1`, `pypdf 6.21.4`, `pytest 9.2.0`, `git`.
- **Not Installed in Sandbox** (optional in `pyproject.toml`): `scikit-learn`, `streamlit`, `networkx`, `rdflib`, `sentence-transformers`.
- **Design Decision**: Core metric calculations (Precision, Recall, F1, Confusion Matrix, ECE, Cohen's kappa, Fleiss' kappa, MRR, MAP, NDCG, graph integrity) are implemented cleanly in pure Python + NumPy/SciPy so the entire MVP runs with zero missing-package errors on CPU, while optional `streamlit` dashboard UI (`dashboard/app.py`) separates pure-Python data access (`dashboard/data_access.py`) from Streamlit rendering so all dashboard logic is 100% unit-tested.

---

## B. Integration Assessment

| Component | Availability | Integration Strategy |
|---|---|---|
| Local SQLite (`database/evaluation.db`) | **Available** | Full 26-table relational schema with migrations, FK constraints, UTC timestamps, SHA-256 provenance. |
| Corpus / Metadata / Annotation / Taxonomy / Classification (001–006) | **Missing upstream** | Explicit Python adapter interfaces in `src/integrations/` with `ADAPTER_MODE = "synthetic_placeholder"` when upstream dirs are absent; auto-detects live directories when mounted on Dell Precision 7540. |
| Knowledge Graph (007 / Neo4j) | **Missing upstream** | In-memory & SQLite graph representation adapter; explicitly marks Neo4j live integration as `NOT_CONNECTED`. |
| Sovereign Legal Memory (008 / FTS5 / Qdrant) | **Missing upstream** | Real local SQLite FTS5 + BM25-style test adapter in `src/integrations/retrieval_adapter.py` so retrieval evaluation runs against real FTS5 queries on synthetic corpus; Qdrant marked `OPTIONAL_NOT_CONNECTED`. |
| Answer Generation Interface | **Not Present** | `AnswerGroundingEvaluator` checks `answer_generator_available` flag; runs on synthetic answer-grounding test cases when explicitly enabled for benchmark testing, and reports `INTERFACE_ABSENT` for live system checks. |
| Judicial Transparency (009) | **Sibling Present** | Aligned status enums (`DRAFT`, `PROPOSED`, `UNDER_REVIEW`, `NEEDS_CORRECTION`, `VERIFIED`, `APPROVED_FOR_INTERNAL_USE`, `APPROVED_FOR_PUBLIC_RELEASE`, `REJECTED`, `SUPERSEDED`, `WITHDRAWN`) and JSON export contract. |

---

## C. Implementation Plan & Risk Register

### Prioritised Phases
1. **Phase 2 — Governance & Schemas**: 6 governance policy docs, 6 JSON schemas, 4 YAML configs.
2. **Phase 3 — Database & Core Engine**: 26-table `schema.sql`, migration runner, repository layer, SHA-256 provenance & reproducibility tracker.
3. **Phase 4 — Metric Library**: Tested pure-Python/NumPy/SciPy metrics for all domains.
4. **Phase 5 — Synthetic Benchmark**: Generator producing 40+ explicit scenarios (clearly marked `is_synthetic=True`, `source_type="SYNTHETIC"`).
5. **Phase 6 — Component Evaluators & Adapters**: All 10 domain evaluators + 9 integration adapters.
6. **Phase 7 — Reporting & Dashboard**: 18 Markdown reports + JSON scorecard + Streamlit dashboard & data-access layer.
7. **Phase 8 — Testing & Security**: 70+ automated tests across `unit/`, `integration/`, `security/`, and `regression/`.

### Risk Register
| Risk ID | Description | Severity | Mitigation |
|---|---|---|---|
| R-001 | Upstream directories 001–008 absent in sandbox | High | Explicit adapter pattern; never fabricate live connections; document `ADAPTER_MODE`. |
| R-002 | Synthetic benchmark mistaken for real judicial performance | Critical | Hard-coded `[SYNTHETIC BENCHMARK]` watermarks in datasets, DB rows, and every report. |
| R-003 | AI-generated labels treated as ground truth | Critical | Enforced `gold_standard.py` separation + DB check blocking unreviewed AI labels from gold tables. |
| R-004 | Prompt injection in judgment text | High | Treat all judgment/retrieved text as untrusted data; dedicated security tests for injection payloads. |
| R-005 | PII / restricted data leakage in exports/dashboard | Critical | Preliminary automated regex/pattern screening + strict `APPROVED_FOR_PUBLIC_RELEASE` filter on public exports. |
