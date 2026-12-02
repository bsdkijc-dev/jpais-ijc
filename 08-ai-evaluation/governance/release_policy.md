# Release Policy

## 1. Public Release Gate
No dataset, report, or benchmark artifact may be marked `APPROVED_FOR_PUBLIC_RELEASE` or exported to public channels without:
1. Reproducible run status (`COMPLETED` with valid SHA-256 provenance).
2. Zero unresolved `CRITICAL` privacy or security findings.
3. Explicit `human_approvals` record signed by an authorised human reviewer.
4. Clear synthetic vs. human-verified labelling.

## 2. No Automatic Publication
Scripts in `08-ai-evaluation/` never push to GitHub, Kaggle, or external registries automatically.
