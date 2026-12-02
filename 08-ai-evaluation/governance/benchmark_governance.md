# Benchmark Governance Policy

## 1. Benchmark Registry
Every benchmark must be registered in `evaluation_benchmarks` and `benchmark_versions` with:
- Unique `benchmark_id` and semantic `benchmark_version`
- Target JPAIS-IJC domain (`corpus`, `metadata`, `annotation`, `taxonomy`, `classification`, `knowledge_graph`, `retrieval`, `answer_grounding`, `privacy`, `performance`)
- Explicit `source_type` (`SYNTHETIC`, `HUMAN_VERIFIED_PUBLIC`, `APPROVED_INTERNAL`, `AI_CANDIDATE`)
- Lifecycle status (`DRAFT`, `PROPOSED`, `UNDER_REVIEW`, `NEEDS_CORRECTION`, `VERIFIED`, `APPROVED_FOR_INTERNAL_USE`, `APPROVED_FOR_PUBLIC_RELEASE`, `REJECTED`, `SUPERSEDED`, `WITHDRAWN`)

## 2. Mandatory Test Scenarios
Every release benchmark suite must include test coverage for all 40 core reliability, legal fidelity, temporal, privacy, and prompt-injection scenarios defined in `config/benchmark.yaml`.

## 3. Regression Gates
New code or model versions must be tested against registered regression suites (`scripts/run_regression_tests.py`). Any drop exceeding configured tolerances triggers a `REGRESSION_DETECTED` flag requiring human adjudication.
