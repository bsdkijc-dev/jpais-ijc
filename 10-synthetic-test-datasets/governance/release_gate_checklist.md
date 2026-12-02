# Release Governance Lifecycle & Human Approval Gate

All generated datasets default to private local assets (`GENERATED`) and MUST progress sequentially through the following states in `database/jpais_synthetic.db` and `manifest.json`:

1. `GENERATED` — Deterministic run completed with seed, UTC timestamp, config, and SHA-256 hashes recorded.
2. `SCHEMA_VALIDATED` — All 10 domains pass Draft 2020-12 JSON Schema validation.
3. `QUALITY_VALIDATED` — Completeness, complexity-level distribution, and relational integrity checks pass.
4. `PROVENANCE_VALIDATED` — `generation_runs`, `synthetic_provenance`, and `dataset_hashes` verify cleanly.
5. `PRIVACY_REVIEWED` — Zero real PII patterns, zero real statute fabrications, and mandatory watermarks verified.
6. `HUMAN_REVIEWED` — Manual inspection logged in `dataset_release_reviews`.
7. `APPROVED_FOR_RELEASE` — Explicit `human_approvals.decision = 'APPROVED'` recorded with reviewer name and timestamp.
8. `PUBLISHED` — Released to approved target (`bsdkijc-dev` on GitHub or `judicialcollege` on Kaggle).

**Hard Release Block:** Any export or push script targeting GitHub or Kaggle MUST abort if `human_approvals.decision != 'APPROVED'` or if any SHA-256 hash mismatches.
