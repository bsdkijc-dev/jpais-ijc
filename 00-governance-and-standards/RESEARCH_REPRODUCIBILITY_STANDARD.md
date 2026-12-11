# JPAIS-IJC Research Reproducibility Standard

- **Document ID**: `STD-RR-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Independent Quality Reviewer (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Ensures all empirical analyses, validation runs, benchmarks, and AI experiments in JPAIS-IJC can be independently reproduced on local hardware.

## 2. Scope

Applies to all Python scripts, notebooks, validation engines, evaluation benchmarks, and dataset generation pipelines.

## 3. Definitions

- **Reproducible Run**: An execution producing identical or bounded-tolerance outputs given identical inputs, pinned dependencies, and fixed random seeds.

## 4. Responsibilities

- **Technical Administrator** (`TO_BE_ASSIGNED`): Pins dependencies (`requirements.txt`) and documents execution commands.
- **Independent Quality Reviewer** (`TO_BE_ASSIGNED`): Verifies reproducibility during quality audits.

## 5. Requirements

1. **Deterministic Dependencies**: Pin package versions in `requirements.txt` and use isolated virtual environments (`.venv`).
2. **Environment Independence**: Governance validation must run CPU-only on standard Ubuntu/Debian Python 3 without paid APIs or cloud services.
3. **Seed & Config Logging**: Log random seeds, timestamps, and input hashes in validation/experiment outputs.

## 6. Workflow

Pin Environment -> Fix Seeds -> Execute Pipeline -> Archive Provenance & Outputs -> Independent Verification.

## 7. Control Mechanisms

Automated `pytest` suite and `validation/` scripts producing deterministic JSONL audit logs.

## 8. Evidence Requirements

`requirements.txt`, exact CLI commands, and `reports/VALIDATION_REPORT.md`.

## 9. Exceptions

Non-deterministic LLM outputs must log model ID, version, temperature, prompt hash, and retrieval snapshot.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Research Reproducibility Standard | `JPAIS-IJC-GOV-001` |
