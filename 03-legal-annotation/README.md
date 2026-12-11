# JPAIS-IJC — Module 03: Legal Annotation Intelligence & Human Verification (`03-legal-annotation`)

**Agent ID:** `JPAIS-IJC-ANNOTATION-004`  
**Version:** `1.0.0`  
**Status:** Operational MVP (Synthetic `S0_SYNTHETIC` Verified; Upstream `00`–`02` Dependency Gaps Documented)

## Mission

Transform eligible judicial judgment documents and verified metadata into **source-grounded, structured, reproducible, human-verified legal annotations** for judicial transparency, legal research, legal knowledge graphs (`06-legal-knowledge-graph`), and sovereign legal memory (`07-sovereign-legal-memory`).

## Upstream Dependency Status

Inspection of the workspace (`jpais-ijc/`) identified that the following upstream modules are not present in this environment:

| Upstream Module | Expected Artifacts | Status in Environment | Handling in `03-legal-annotation` |
|---|---|---|---|
| `00-governance-and-standards/` | `DATA_GOVERNANCE_POLICY.md`, `DATA_CLASSIFICATION_STANDARD.md`, `LEGAL_ANNOTATION_STANDARD.md`, `PROVENANCE_AND_TRACEABILITY_STANDARD.md`, `DATA_QUALITY_STANDARD.md`, `HUMAN_REVIEW_AND_APPROVAL_STANDARD.md`, `PRIVACY_AND_ANONYMISATION_STANDARD.md` | **NOT PRESENT** | Local aligned standards implemented without conflicting rules; upstream gate checks enforced via explicit eligibility & privacy flags (`eligibility_status`, `privacy_screening_status`). |
| `01-public-judgment-corpus/` | Approved corpus registry & eligible judgment documents | **NOT PRESENT** | Pipeline blocks any document lacking verified corpus eligibility; all tests and demonstrations use `S0_SYNTHETIC` synthetic judgments. |
| `02-judgment-metadata/` | `METADATA_STANDARD.md` & canonical verified metadata records | **NOT PRESENT** | Case identification fields (`court`, `case_number`, `case_type`, `procedural_stage`, `judgment_date`, `document_id`) are consumed from verified metadata inputs rather than invented. |

## Core Principles

1. **Source-Grounded Annotation:** Every substantive annotation links to `document_id`, `judgment_id`, `section_label`, `start_character`, `end_character`, `source_text`, `source_text_hash`, and `verification_status`.
2. **Strict Semantic Separation:** Party allegations, evidentiary material, court findings, legal rules, party submissions, judicial reasoning, judicial conclusions, dispositions, annotator interpretations, and AI suggestions are never collapsed into a generic summary.
3. **Human Verification Gate:** AI-generated and rule-extracted annotations remain `PENDING_HUMAN_REVIEW` candidate records and cannot self-approve to `VERIFIED` or be exported to public datasets.
4. **Indonesian Judicial Domain Adaptability:** Core ontology supports General Criminal, General Civil, Religious, Administrative, Military, Tax, Commercial/Competition, and Constitutional domains.
5. **Zero External APIs:** Pure local Python 3.11 + SQLite + JSON Schema + PyYAML + DuckDB-compatible exports + optional Streamlit console.

## Quickstart

```bash
cd jpais-ijc/03-legal-annotation

# Run full automated test suite (30+ tests)
pytest -v

# Run end-to-end synthetic pipeline & generate inventory/quality/agreement/discrepancy reports
python3 -m annotation.annotation_engine --run-synthetic-demo

# Launch local human verification dashboard (optional)
streamlit run dashboard/app.py
```

## Directory Layout

- `schemas/` — Versioned JSON Schemas (`annotation`, `passage`, `legal_issue`, `reasoning`, `evidence`, `legal_reference`, `review`)
- `ontology/` — YAML controlled vocabularies and Indonesian judicial domain extensions
- `extraction/` — Rule-based segmentation, section detection, and candidate extractors
- `annotation/` — Engine, normaliser, validator, merger, and controlled exporter
- `verification/` — Review queue, human review workflow, discrepancy manager, IAA metrics, adjudication
- `database/` — SQLite 20-table schema, models, and migrations
- `services/` — Provenance, confidence, quality, versioning, and export services
- `templates/` & `examples/` — YAML record templates and `S0_SYNTHETIC` JSON fixtures
- `dashboard/` — Local Streamlit human-review & quality console
- `tests/` — 30+ automated tests covering schema, grounding, separation, IAA, and release gates
- `reports/` — Actual execution reports (`ANNOTATION_INVENTORY_REPORT.md`, `ANNOTATION_QUALITY_REPORT.md`, `REVIEWER_AGREEMENT_REPORT.md`, `DISCREPANCY_REPORT.md`, `IMPLEMENTATION_REPORT.md`)
