# JPAIS-IJC Legal Taxonomy Standard

- **Document ID**: `STD-LT-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Research and Annotation Reviewer (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Establishes controlled vocabularies and hierarchical legal taxonomies for classifying courts, jurisdictions, case types, legal domains, and knowledge graph entities across JPAIS-IJC.

## 2. Scope

Applies to metadata extraction, legal annotation, `05-case-classification/`, and `06-legal-knowledge-graph/`.

## 3. Definitions

- **Controlled Vocabulary**: Standardised set of permitted category codes preventing free-text drift.

## 4. Responsibilities

- **Research and Annotation Reviewer** (`TO_BE_ASSIGNED`): Approves new taxonomy terms.
- **Data Steward** (`TO_BE_ASSIGNED`): Maintains taxonomy mappings and version history.

## 5. Requirements

1. **Top-Level Case Types**: `CONSTITUTIONAL`, `CRIMINAL`, `CIVIL`, `ADMINISTRATIVE`, `COMMERCIAL`, `LABOR`, `TAX`, `RELIGIOUS`, `MILITARY`, `SYNTHETIC_TEST`.
2. **Knowledge Graph Entity Types**: `Judgment`, `Court`, `StatutoryProvision`, `LegalIssue`, `LegalPrinciple`, `Precedent`, `PartyRole` (anonymised).
3. **Versioned Codes**: Taxonomy changes require a minor or major version bump in `VERSION_REGISTER.csv`.

## 6. Workflow

Proposed Term -> Overlap Check -> Research/Annotation Reviewer Approval -> Versioned Taxonomy Update.

## 7. Control Mechanisms

Schema enum constraints and downstream validation checks.

## 8. Evidence Requirements

Taxonomy change request (`templates/change_request_template.md`) and approval entry.

## 9. Exceptions

Unmapped legacy terms must be tagged `OTHER_PENDING_MAPPING` and escalated for taxonomy review.

## 10. Review Cycle

Reviewed semi-annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Legal Taxonomy Standard | `JPAIS-IJC-GOV-001` |
