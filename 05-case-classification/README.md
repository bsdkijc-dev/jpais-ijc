# JPAIS-IJC `05-case-classification`

**Judicial Case Classification Intelligence & Decision-Support Agent (Micro-Agent 006)**

Version: `1.0.0`  
Target Environment: Dell Precision 7540 (Ubuntu Desktop, 64 GB RAM, NVIDIA Quadro T2000 4 GB VRAM, 512 GB SSD)  
Design Principles: Local-first, open-source, zero-additional-cost, offline-capable, source-grounded, human-governed.

## Core Principle

> Every judicial classification must be traceable to evidence, connected to a controlled legal concept, explainable to a human reviewer, and distinguishable from an automated prediction.

Automated classification is **decision support**, never a judicial finding or an officially verified legal classification. No automated classification can transition to `VERIFIED` without an authorised human decision.

## Classification Dimensions

1. `legal_domain` — Legal Domain (Criminal, Civil, Religious, Administrative, Military, Tax, Commercial, Competition, Constitutional, Other)
2. `case_type` — Case Type (preserves original source terminology alongside normalized, court-specific, procedural, and related categories)
3. `legal_issue` — Legal Issue (multi-label, passage- and provision-grounded)
4. `legal_principle` — Legal Principle & Doctrine (distinguishes `EXPLICITLY_CITED`, `REASONING_DERIVED`, `ANNOTATOR_INTERPRETATION`, `AI_CANDIDATE`)
5. `procedural_stage` — Procedural Stage (First Instance, Appeal, Cassation, Judicial Review, Execution, Other)
6. `evidence_type` — Evidence Category (distinguishes `MENTIONED`, `SUBMITTED`, `ADMITTED`, `CHALLENGED`, `ASSESSED`, `REJECTED_OR_LIMITED`)
7. `judicial_reasoning` — Judicial Reasoning Category (Statutory, Fact, Evidence, Procedural, Jurisdictional, Legal Qualification, Constitutional, Administrative)
8. `outcome_remedy` — Outcome & Remedy (distinguishes procedural disposition, substantive decision, judicial remedy, and enforcement status)

## Quickstart CLI

```bash
# 1. Initialise SQLite operational database (19 tables)
python3 scripts/initialise_database.py

# 2. Dry-run classification on synthetic pilot dataset
python3 scripts/run_classification.py --input datasets/synthetic/pilot_judgments.json --dry-run

# 3. Generate and persist classification candidates
python3 scripts/generate_candidates.py --input datasets/synthetic/pilot_judgments.json

# 4. Validate schemas, provenance, and status gates
python3 scripts/run_validation.py

# 5. Evaluate against human-verified synthetic reference labels
python3 scripts/evaluate_classifier.py

# 6. Generate markdown reports
python3 scripts/generate_reports.py

# 7. Run automated test suite (40+ tests)
pytest -q

# 8. Launch local Streamlit human review dashboard (when streamlit is installed)
streamlit run dashboard/app.py --server.address 127.0.0.1
```

## Upstream Dependency Status

During Phase 1 Repository Audit, upstream directories (`00-governance-and-standards/`, `01-public-judgment-corpus/`, `02-judgment-metadata/`, `03-legal-annotation/`, `04-legal-taxonomy/`) were not present in the local workspace. Documented compatibility interfaces are provided in `interfaces/upstream_compatibility.py` and `dimensions/*/concepts.yaml` with explicit `UNRESOLVED_DEPENDENCY` markers.
