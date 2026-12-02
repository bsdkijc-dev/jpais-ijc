# Release Staging & `.gitignore` Audit

- **Generated**: 2026-12-02T07:39:00Z (UTC)
- **Module**: `jpais-ijc/08-ai-evaluation/`
- **Publication Action Taken**: **NONE** (local audit only; no external push executed).

---

## 1. `.gitignore` Verification
Updated `.gitignore` to exclude:
- `database/*.db`, `database/*.db-journal`, `database/*.db-wal`, `database/*.db-shm` (prevents local SQLite state from being committed).
- `datasets/restricted/` and `datasets/internal_unapproved/`.
- `.env`, `*.log`, `.venv/`, `__pycache__/`, `.pytest_cache/`.

## 2. File Classification for Manual Staging

### A. Safe for Code-Only GitHub Repository (No Confidential Data)
- `README.md`, `CHANGELOG.md`, `pyproject.toml`, `requirements.txt`, `.gitignore`
- `governance/*.md`, `architecture/*.md`, `schemas/*.schema.json`, `config/*.yaml`
- `database/schema.sql`, `database/migrations/001_initial_schema.sql`
- `src/**`, `dashboard/**`, `scripts/**`, `tests/**`

### B. Synthetic Benchmark & Reports (Requires `REV-*` Approval Before Public Release / Kaggle / Pages)
- `datasets/synthetic/jpais_ijc_synthetic_benchmark_v1.json` (`source_type: SYNTHETIC`, `approval_status: APPROVED_FOR_INTERNAL_USE`)
- `datasets/manifests/DS-SYNTH-BENCH-001.manifest.json`
- `reports/implementation/integrated_scorecard.json` and `reports/**/*.md` (currently `reviewer_status: UNDER_REVIEW`)

### C. Local-Only / Excluded From Git & Kaggle
- `database/evaluation.db` (excluded via `.gitignore`)
- Any future `datasets/restricted/` or `datasets/internal_unapproved/` files

## 3. Manual Pre-Push Checklist (Dell Precision 7540)
1. Confirm `git status` shows no `.db`, `.env`, or restricted dataset files.
2. Run `pytest -q` and `python3 scripts/verify_integrity.py`.
3. Record human approval (`APPROVED_FOR_PUBLIC_RELEASE` via `src/governance/approvals.py`) for any dataset or report you choose to publish.
4. Execute `git push` / GitHub Pages / `kaggle datasets` commands manually from your workstation.
