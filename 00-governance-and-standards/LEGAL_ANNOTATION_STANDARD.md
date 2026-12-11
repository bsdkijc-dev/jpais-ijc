# JPAIS-IJC Legal Annotation Standard

- **Document ID**: `STD-LA-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Research and Annotation Reviewer (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Governs Layer D legal annotation rules, ensuring structured, reproducible, and origin-transparent legal analysis without misrepresenting AI or researcher interpretations as judicial statements.

## 2. Scope

Applies to all manual, machine-assisted, and AI-assisted annotations conforming to `schemas/annotation.schema.json`.

## 3. Definitions

- **Content Origin**: Explicit label distinguishing (1) Original source content, (2) Machine-extracted content, (3) Human-verified content, (4) Researcher interpretation, and (5) AI-generated analytical suggestions.

## 4. Responsibilities

- **Research and Annotation Reviewer** (`TO_BE_ASSIGNED`): Reviews annotation accuracy, statutory grounding, and origin labels.
- **Data Steward** (`TO_BE_ASSIGNED`): Maintains `schemas/annotation.schema.json` and `templates/annotation_template.yaml`.

## 5. Requirements

Every annotation record must govern and distinguish:
1. **Case identification** (`judgment_id`, `annotation_id`).
2. **Court and jurisdiction** (linked via `judgment_id`).
3. **Case type** and **Procedural history**.
4. **Legal issues** (`legal_issue` structured array).
5. **Relevant statutory provisions** (`statutory_references` structured array).
6. **Legal reasoning** (`reasoning_summary`) and **Judicial considerations**.
7. **Evidence categories**, **Claims and arguments**, and **Decision and disposition** (`decision_summary`).
8. **Legal principles** and **Precedent references**.
9. **Annotation confidence** (`confidence` in `[0.0, 1.0]`) and **Reviewer status** (`review_status`, `reviewer_role`).
10. **Strict Origin Separation**: Every annotation must explicitly classify its `content_origin` (`ORIGINAL_SOURCE`, `MACHINE_EXTRACTED`, `HUMAN_VERIFIED`, `RESEARCHER_INTERPRETATION`, `AI_SUGGESTED`). AI-generated interpretations must **never** be presented as original judicial statements.

## 6. Workflow

Judgment Verified -> Annotation Drafting -> Origin Labelling -> Schema Validation -> Human Reviewer Verification (`APPROVED` / `REJECTED`).

## 7. Control Mechanisms

`schemas/annotation.schema.json` enforces structured arrays for `legal_issue` and `statutory_references`, `content_origin` enum, and `review_status`.

## 8. Evidence Requirements

Validated annotation JSON/YAML linked to `provenance_reference` and human `reviewer_role`.

## 9. Exceptions

Exploratory AI drafts may exist in `DRAFT` status only and must never be included in `RELEASED` datasets without human review.

## 10. Review Cycle

Reviewed annually or when `annotation_schema_version` increments.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Legal Annotation Standard | `JPAIS-IJC-GOV-001` |
