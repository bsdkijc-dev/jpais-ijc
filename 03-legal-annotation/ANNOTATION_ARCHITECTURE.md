# Annotation Architecture (`ANNOTATION_ARCHITECTURE.md`)

## 1. Pipeline Overview

```
Eligible Judgment Document (from Agent 002 — eligibility & privacy gates passed)
          |
          v
Verified Judgment Metadata (from Agent 003 — court, case_number, judgment_date)
          |
          v
Document Segmentation (extraction/passage_segmenter.py)
          |
          v
Section and Passage Identification (extraction/section_detector.py)
          |
          v
Candidate Annotation Extraction (extraction/*_extractor.py)
          |
          v
Legal Annotation Classification & Normalisation (annotation/annotation_normaliser.py)
          |
          v
Field-Level Provenance (services/provenance_service.py — SHA-256 hash, offsets, OCR flags)
          |
          v
Schema and Quality Validation (annotation/annotation_validator.py, services/quality_service.py)
          |
          v
Human Verification & Adjudication (verification/*)
          |
          v
Approved Annotation Registry (database/schema.sql — 20 SQLite tables)
          |
          +---------------------------+
          |                           |
          v                           v
Legal Taxonomy                  Knowledge Graph (06-legal-knowledge-graph)
          |
          v
Sovereign Legal Memory (07-sovereign-legal-memory)
```

## 2. Architectural Guarantees

1. **Eligibility & Privacy Gate:** `annotation_engine.py` refuses any document where `eligibility_status != "ELIGIBLE"` or `privacy_screening_status not in ("CLEARED", "SYNTHETIC_SAFE")`.
2. **Non-Destructive Versioning:** `version_service.py` and `annotation_versions` preserve every prior state when an annotation is corrected or adjudicated.
3. **Strict Origin Separation:** `AI_SUGGESTED` and `RULE_BASED_EXTRACTED` records are isolated from `HUMAN_VERIFIED` and `APPROVED_FOR_PUBLIC_RELEASE` exports.
4. **Upstream/Downstream Compatibility:** Export manifests include `export_id`, `judgment_id`, `schema_version`, `annotation_version`, `source_references`, `verification_status`, `provenance`, `classification`, and `release_approval_reference`.
