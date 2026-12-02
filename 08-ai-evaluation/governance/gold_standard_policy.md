# Gold-Standard Dataset Policy

## 1. Strict Separation of Reference Pools
Reference datasets are strictly partitioned into four isolated pools:
1. `SYNTHETIC`: Controlled synthetic test data (`datasets/synthetic/`).
2. `HUMAN_VERIFIED_PUBLIC`: Public judgments verified and adjudicated by qualified human reviewers (`datasets/gold_standard/`).
3. `APPROVED_INTERNAL`: Authorised internal evaluation samples (never exported publicly).
4. `AI_CANDIDATE`: AI-generated candidate outputs (never treated as ground truth without independent human review).

## 2. Anti-Contamination & Split Rules
- **Zero AI Ground-Truth Promotion**: AI-generated annotations or labels cannot enter `gold_standard_labels` unless `reviewer_status == 'VERIFIED'` and an independent human adjudication record exists.
- **No Leakage Splitting**: Related judgments, duplicate documents, and near-duplicate passages must be grouped together before creating `train` / `validation` / `test` / `external_eval` splits.
- **Chronological Separation**: Temporal generalisation benchmarks must split strictly by `judgment_date` so future rulings do not leak into earlier training/validation folds.
