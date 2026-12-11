# Taxonomy Governance Charter (`04-legal-taxonomy`)

**Status:** PROPOSED (Pending formal adoption by JPAIS-IJC Governance Board)  
**Version:** 1.0.0

## 1. Purpose
This charter governs the design, maintenance, validation, and human approval of the Indonesian Legal Taxonomy System within `jpais-ijc/04-legal-taxonomy/` for the Indonesian Judicial College (IJC) / JPAIS-IJC architecture.

## 2. Core Principles
1. **Dimensional Separation:** Legal domains, case types, legal issues, doctrines, legislation/provisions, procedural stages, evidence categories, judicial reasoning categories, remedies/outcomes, and courts/jurisdictions MUST remain independent concept schemes.
2. **Source Grounding:** Every substantive legal concept must be backed by a verifiable authoritative legal source or explicitly labelled `PROPOSED` / `UNVERIFIED` / `NEEDS_LEGAL_REVIEW`.
3. **Human Sovereignty:** Automated extraction, mapping, or AI suggestions may never self-approve a concept. Only an authorized human legal reviewer may transition a concept to `APPROVED` or `ACTIVE`.
4. **Non-Destructive Evolution:** Historical concepts and deprecated labels are never deleted; they remain traceable via temporal versioning and audit logs.
5. **Local-First & Data Protection:** No confidential judicial data, PII, or unapproved external APIs may be introduced into the taxonomy database.
