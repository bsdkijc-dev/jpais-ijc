# JPAIS-IJC Repository Audit & Compatibility Map (Phase 1)

**Agent:** JPAIS-IJC Micro-Agent 011 (`10-synthetic-test-datasets/`)  
**Audit Date (UTC):** 2026-12-02  
**Execution Context:** Cloud Sandbox Build (pre-deployment package for Dell Precision 7540 `~/JPAIS/venv`)

---

## 1. Environment & Upstream Visibility Notice

Directories `00-governance-and-standards/` through `09-judicial-transparency/` of the parent `jpais-ijc/` repository reside on the target Dell Precision 7540 workstation and are **not mounted** inside this cloud build sandbox. In accordance with strict grounding rules, no unverified upstream file paths, schema fields, or implementation statuses are assumed.

To complete the live read-only inspection on the Dell Precision 7540 without modifying any files in `00`–`09`, run:

```bash
cd ~/jpais-ijc/10-synthetic-test-datasets
python3 scripts/audit_upstream_repos.py --root .. --output reports/implementation/repository_audit.md
```

---

## 2. Planned Compatibility & Dependency Map (Agents 001–010)

All integration adapters will be isolated inside `10-synthetic-test-datasets/src/integrations/` (zero writes to `00`–`09`).

| Upstream Agent | Directory | Expected Interface / Artifact | Micro-Agent 011 Synthetic Domain | Integration Status |
| :--- | :--- | :--- | :--- | :--- |
| **001** | `00-governance-and-standards/` | Data classification (`S0`, `P0`–`P4`), PII rules | `S0_SYNTHETIC` policy & privacy validator | Pending local audit |
| **002** | `01-public-judgment-corpus/` | Judgment JSONL / plain-text schema | `SYN-JDG-*` (Synthetic Judgment Corpus) | Pending local audit |
| **003** | `02-judgment-metadata/` | Normalized metadata & docket parser | `SYN-META-*` (Clean + noisy metadata pairs) | Pending local audit |
| **004** | `03-legal-annotation/` | Span & structural legal annotation schema | `SYN-ANN-*` (`PARTY_ALLEGATION` vs `JUDICIAL_FINDING`) | Pending local audit |
| **005** | `04-legal-taxonomy/` | SKOS / legal issue taxonomy | `SYN-TAX-*` (`TEST_ONLY_CONCEPT` hierarchies) | Pending local audit |
| **006** | `05-case-classification/` | Single/multi-label & hierarchical splits | `SYN-CLS-*` (Imbalanced legal-aid splits) | Pending local audit |
| **007** | `06-legal-knowledge-graph/` | Neo4j / NetworkX node & edge schema | `SYN-GRAPH-*` (Nodes, edges, broken-edge fixtures) | Pending local audit |
| **008** | `07-sovereign-legal-memory/` | Offline vector + symbolic memory store | `SYN-MEM-*` (Multi-hop & abstention queries) | Pending local audit |
| **009** | `08-ai-evaluation/` | RAG retrieval & grounding benchmarks | `SYN-QRY-*` & `SYN-GRD-*` (Graded relevance & claim checks) | Pending local audit |
| **010** | `09-judicial-transparency/` | Public catalogues & audit disclosures | `SYN-TRN-*` (Data dictionaries & approval logs) | Pending local audit |
