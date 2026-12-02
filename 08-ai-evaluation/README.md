# JPAIS-IJC 08 — AI Evaluation, Reliability, Safety & Benchmarking Framework

> **Disclaimer**: This is an independent research and technical evaluation framework for the Indonesia Judicial Corpus (JPAIS-IJC). It is **not** an official system of the Supreme Court of Indonesia (*Mahkamah Agung Republik Indonesia*) or any court institution. Evaluation scores are decision-support evidence, never autonomous institutional approvals.

## Overview

`08-ai-evaluation` provides an evidence-based, source-grounded, reproducible, privacy-preserving, and human-governed evaluation framework for all JPAIS-IJC components (Micro-Agents 001–009):

1. **Corpus Quality Evaluator** — PDF readability, SHA-256 consistency, duplicate detection, provenance & privacy screening.
2. **Metadata Extraction Evaluator** — Court, level, jurisdiction, case number, judgment date, normalization vs. original values.
3. **Legal Annotation Evaluator** — Distinction between party allegations, evidence, court-established facts, reasoning, and dispositions; Cohen's kappa & Fleiss' kappa with distribution checks.
4. **Legal Taxonomy Evaluator** — `EXACT_MATCH` through `NO_MATCH`/`AMBIGUOUS`, hierarchy consistency, orphan & deprecated concepts.
5. **Case Classification Evaluator** — Single-label & multi-label metrics, macro/micro/weighted F1, class imbalance, calibration (ECE).
6. **Knowledge Graph Evaluator** — Node/edge referential integrity, provenance coverage, temporal validity, citation non-precedent guardrails.
7. **Sovereign Legal Memory & Retrieval Evaluator** — Precision@K, Recall@K, MRR, MAP, NDCG, latency, temporal & provenance correctness.
8. **Legal Answer Grounding Evaluator** — Claim-to-source traceability, citation precision/recall, abstention, allegation vs. finding separation (active only when an answer-generation interface exists).
9. **Privacy & Safety Evaluator** — PII/NIK/minor exposure screening, prompt injection in judgment text, cross-dataset leakage, export controls.
10. **Performance & Resource Evaluator** — CPU-first execution time, memory footprint, throughput, DB query latency, reproducibility verification.

## Quick Start (Local, Zero-Cost, CPU-First)

```bash
cd jpais-ijc/08-ai-evaluation
bash scripts/setup.sh
python3 scripts/initialise_db.py
python3 scripts/generate_synthetic_benchmark.py
python3 scripts/run_evaluation.py
python3 scripts/run_regression_tests.py
python3 scripts/generate_scorecard.py
python3 scripts/verify_integrity.py
pytest -q
```

Optional local Streamlit dashboard (requires `streamlit`):

```bash
streamlit run dashboard/app.py --server.address 127.0.0.1
```

## Important Limitations

- Developed and verified in a local sandbox environment using **synthetic benchmark datasets** because upstream directories `00-governance-and-standards/` through `07-sovereign-legal-memory/` were not present in the build environment (see `reports/baseline/repository_audit_and_integration_assessment.md`).
- All upstream integrations use explicit, clearly identified adapters (`src/integrations/`) that can connect to live local repositories on the Dell Precision 7540 once mounted.
- Synthetic benchmark scores demonstrate framework mechanics and failure detection—**never** real-world judicial performance.
- Human review and explicit approval (`APPROVED_FOR_INTERNAL_USE` / `APPROVED_FOR_PUBLIC_RELEASE`) are mandatory for all consequential decisions.
