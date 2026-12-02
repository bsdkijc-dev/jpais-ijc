# Security & Sovereignty Report

- **Local-First Processing:** `VERIFIED` (SQLite, DuckDB, NumPy run 100% locally).
- **External LLM Calls:** `DISABLED BY DEFAULT` (`external_llm_calls_allowed: false` in `models/local-model-config.yaml`).
- **Paid APIs / Cloud Uploads:** `NONE`.
- **Hardcoded Credentials:** `NONE`.
- **Synthetic Data Separation:** `VERIFIED` (`is_synthetic = 1` and `source_status = 'SYNTHETIC_DEMO'`).
- **Authority Guardrail:** `VERIFIED` (`AI_SUGGESTED` records cannot outrank `VERIFIED` primary sources).
