# Classification Governance Policy (`05-case-classification`)

**Status:** ACTIVE (Local Compatibility Baseline — Pending `00-governance-and-standards/` Alignment)  
**Version:** 1.0.0  

## 1. Purpose
This document establishes the governance framework for the JPAIS-IJC Judicial Case Classification Intelligence & Decision-Support module (`05-case-classification/`).

## 2. Core Governance Principles
1. **Decision Support, Not Judicial Decision-Making**: Automated classifications are candidate suggestions (`MODEL_ESTIMATE` or `RULE_CONFIDENCE`), never judicial findings or officially verified legal classifications.
2. **Human Authority Gate**: No classification record may transition from `CANDIDATE_GENERATED` or `PENDING_HUMAN_REVIEW` to `VERIFIED` or `VERIFIED_WITH_CORRECTIONS` without an explicit, attributed decision from an authorised human reviewer.
3. **Source Grounding & Non-Fabrication**: Every classification must link to verifiable source evidence (judgment ID, metadata ID, annotation ID, or exact passage reference with hash). Page numbers, paragraph offsets, and quotations must never be fabricated. If supporting passages are unavailable, the record must be marked `NEEDS_SOURCE_REVIEW`.
4. **Immutable Versioning & Auditability**: Historical classification versions (`classification_versions`) and human review decisions (`review_decisions`, `audit_logs`) are append-only and must never be overwritten.
5. **Taxonomy Sovereignty (Agent 005)**: This module consumes approved legal taxonomy concepts and identifiers from `04-legal-taxonomy/` (Agent 005) and must never independently redefine governed legal concepts.
6. **Local-First Sovereignty & Privacy**: All processing occurs locally on `127.0.0.1` / local filesystem without paid APIs, commercial AI subscriptions, or external transmission of confidential judicial data. Original judgment files are never modified.
7. **Synthetic Data Separation**: Synthetic test cases must carry `"SYNTHETIC — NOT AN OFFICIAL JUDGMENT"` and must never be mixed with public judgment evaluation pools without explicit separation.
