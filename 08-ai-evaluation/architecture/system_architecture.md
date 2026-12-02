# System Architecture — JPAIS-IJC 08 AI Evaluation

## Overview
The evaluation framework is a modular, local-first Python architecture designed for CPU-first execution on Ubuntu Desktop (Dell Precision 7540) with zero mandatory cloud dependencies.

```
[Integrations / Adapters (001-009)]
          │
          ▼
[Dataset Registry & Splitter] ──► [SQLite DB (26 tables) + File Store]
          │
          ▼
[10 Modular Component Evaluators] ──► [Metric Library] ──► [Error & Failure Analysis]
          │                                                       │
          └──────────────────────► [Reproducibility & Provenance] ◄┘
                                            │
                                            ▼
                         [Reports + Scorecard + Streamlit Dashboard]
                                            │
                                            ▼
                              [Human Governance & Approval Gate]
```

## Layers
1. **Core & Database (`src/core/`, `src/database/`)**: Configuration, Pydantic models, SHA-256 hashing, provenance tracking, and SQLite persistence.
2. **Governance (`src/governance/`)**: Status state machine, gold-standard separation, and human approval enforcement.
3. **Datasets & Benchmarks (`src/datasets/`, `src/benchmarks/`)**: Leakage-safe grouped/chronological splitting, synthetic 40-scenario generator, and benchmark runner.
4. **Evaluators & Metrics (`src/evaluators/`, `src/metrics/`)**: Independent evaluators for all 10 JPAIS-IJC domains.
5. **Analysis & Reporting (`src/analysis/`, `src/reporting/`, `dashboard/`)**: Error taxonomy, regression detection, 18 Markdown reports, JSON scorecard, and read-only Streamlit UI.
