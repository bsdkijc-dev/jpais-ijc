# Data Flow & Isolation Boundaries

1. **Raw / Upstream Data** enters via `src/integrations/` adapters (read-only).
2. **Controlled Datasets** are stored as JSONL/JSON files under `datasets/synthetic/`, `datasets/gold_standard/`, or `datasets/approved_public/` with SHA-256 hashes registered in `dataset_versions`.
3. **AI-Generated Outputs** are never written to `gold_standard_labels` without an explicit human `adjudication_records` / `human_approvals` entry.
4. **Public Exports & Dashboard** filter strictly by `approval_status == 'APPROVED_FOR_PUBLIC_RELEASE'` when operating in public mode, preventing restricted or unreviewed records from leaking.
