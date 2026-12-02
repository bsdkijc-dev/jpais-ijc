# Evaluation Pipeline

Each evaluation run executes the following deterministic stages:
1. **Configuration & Seed Lock**: Load `config/evaluation.yaml`, `metrics.yaml`, `privacy.yaml`; compute SHA-256 `configuration_hash`; lock `random_seed`.
2. **Dataset & Provenance Verification**: Verify dataset manifest, `source_hash`, `source_type` (`SYNTHETIC` vs. `HUMAN_VERIFIED_PUBLIC`), and gold-standard separation.
3. **Component Execution**: Run requested domain evaluators independently (never collapsing scores into one universal accuracy number).
4. **Metric & Error Persistence**: Store `evaluation_runs`, `evaluation_metrics`, `evaluation_results`, `evaluation_errors`, and `audit_logs` in SQLite inside transactions.
5. **Regression & Privacy Gate**: Compare against baseline run thresholds and flag any privacy/security failures.
6. **Reporting & Human Review**: Generate Markdown + JSON reports marked `NEEDS_HUMAN_REVIEW` until explicitly approved.
