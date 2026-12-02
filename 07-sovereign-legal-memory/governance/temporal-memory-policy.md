# Temporal Legal Memory Policy

**Module:** `07-sovereign-legal-memory`  
**Status:** Active (v1.0.0)

## 1. Temporal Validity Principle
Never assume that current law applies to a historical judgment. Every legal provision and taxonomy concept version must record `valid_from` and `valid_until` (where `null` indicates currently in force or open-ended) alongside verified legislative instrument metadata.

## 2. Historical Resolution Rules
- **Judgment Date Anchoring**: When evaluating a judgment decided on date $D$, only provisions with `valid_from <= D` and (`valid_until IS NULL` or `valid_until >= D`) are treated as in force on $D$.
- **Amendment & Repeal Chains**: Superseded provisions must link to their `amended_by`, `repealed_by`, or `replaced_by` successor and `transitional_provision` notes.
- **Uncertainty Marking**: If effective dates, repeal dates, or transitional applicability cannot be verified from approved metadata, the system must mark temporal status as `UNCERTAIN` and never infer repeal dates from filenames or unverified secondary sources.
