# JPAIS-IJC — Judicial Intelligence Governance & Standards (`00-governance-and-standards`)

- **Document ID**: `DOC-README-001`
- **Version**: `1.0.0`
- **Status**: 10 documents `RATIFIED`, 11 documents `PROPOSED`
- **Agent ID**: `JPAIS-IJC-GOV-001`
- **Operating Principle**: Sovereign, evidence-based, privacy-preserving, open-standard, human-governed judicial data infrastructure.

---

## 1. Purpose & Scope

This module establishes the foundational institutional, data, classification, annotation, AI accountability, privacy, security, provenance, and publication governance framework for **JPAIS-IJC**.

> **Important Notice**: Ten documents are `RATIFIED` by the project author (see `registers/governance_register.csv`); this is not an act of Mahkamah Agung RI. The other 11 documents are `PROPOSED`. All functional governance roles are marked `TO_BE_ASSIGNED`. No real judicial data is stored in this repository; all validation fixtures use `S0` synthetic data.

## 2. Directory Overview

- `GOVERNANCE_CHARTER.md`, `GOVERNANCE_PRINCIPLES.md`, `DATA_GOVERNANCE_POLICY.md`, `RISK_REGISTER.md` — Core institutional and lifecycle governance.
- `*_STANDARD.md` (17 standards) — Mandatory rules covering classification (`P0`–`P4`, `S0`), access control, privacy/anonymisation, judgment collection, metadata, legal annotation, taxonomy, provenance, quality, AI accountability, publication, version control, reproducibility, security/backup, human review, incident response, and change management.
- `*.csv` (5 registers) — Machine-readable governance, standards, classification, approval, and version registers.
- `schemas/` — JSON Schema (Draft 2020-12) definitions for datasets, judgment metadata, annotations, provenance, and approvals.
- `templates/` — YAML registration/annotation templates and Markdown review checklists.
- `validation/` — Python validation engine (`validate_schemas.py`, `validate_dataset_registry.py`, `validate_provenance.py`, `validate_governance.py`).
- `tests/` — Automated `pytest` suite (19 tests) verifying schema, classification, provenance, approval, and publication controls.
- `examples/` — `S0` synthetic test fixtures.
- `reports/` — Initial assessment, validation report, implementation report, and JSONL audit log (`audit_log.jsonl`).

## 3. Installation & Quickstart (Dell Precision 7540 / Ubuntu Desktop)

```bash
cd jpais-ijc/00-governance-and-standards
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Running Validation & Tests

```bash
python validation/validate_schemas.py
python validation/validate_dataset_registry.py
python validation/validate_provenance.py
python validation/validate_governance.py
pytest tests/ -v
```

All validation runs append an immutable entry to `reports/audit_log.jsonl` and return a non-zero exit code if any critical control fails.

## 5. Governance User & Maintenance Guide

1. **Registering a New Dataset**: Copy `templates/dataset_registration_template.yaml`, assign `P1` (public source pending review) or `S0` (synthetic), and create a matching provenance record (`schemas/provenance.schema.json`).
2. **Human Review Gates**: Complete `templates/privacy_assessment_template.md`, `templates/quality_assessment_template.md`, and `templates/data_release_checklist.md`. Record human decisions in `APPROVAL_REGISTER.csv`.
3. **Revising Standards or Schemas**: Submit `templates/change_request_template.md`, run all `validation/` scripts and `pytest tests/ -v`, update `VERSION_REGISTER.csv` and `CHANGE_LOG.md`, and obtain human sign-off.
