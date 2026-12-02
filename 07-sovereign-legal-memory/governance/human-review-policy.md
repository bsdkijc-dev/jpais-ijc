# Human Review & Verification Policy

**Module:** `07-sovereign-legal-memory`  
**Status:** Active (v1.0.0)

## 1. Verification States
All annotation and memory records must carry one of six explicit verification states:
- `VERIFIED`: Approved by an authorized human legal reviewer.
- `VERIFIED_WITH_CORRECTIONS`: Approved after human modification.
- `PENDING_HUMAN_REVIEW`: Newly ingested or generated; awaiting review.
- `AI_SUGGESTED`: Proposed by automated extraction; unverified.
- `DISPUTED`: Conflicting reviewer assessments or conflicting source evidence.
- `REJECTED`: Invalidated by reviewer; retained only for audit history, excluded from retrieval.

## 2. Role Separation in Context Assembly
Structured legal contexts must never collapse distinct legal roles into a single summary. Party arguments, evidentiary material, judicial findings, judicial reasoning, judicial conclusions, annotator interpretations, and AI suggestions must remain explicitly separated.
