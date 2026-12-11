# Concept Creation Policy

**Status:** PROPOSED  
**Version:** 1.0.0

## 1. Identifier Stability
- Every concept receives an immutable identifier matching `^JPAIS-TAX-[0-9]{6}$` (e.g., `JPAIS-TAX-000001`).
- Preferred or alternative labels may be updated without changing `concept_id`.
- Merging or splitting concepts requires creating successor concepts and marking predecessors `SUPERSEDED` or `DEPRECATED`.

## 2. Labelling Rules
- **Preferred Label (`preferred_label`):** Must be unique within the same `(scheme_id, language)` pair.
- **Primary Language:** Indonesian (`id`) is the primary authoritative language for Indonesian judicial terminology. English (`en`) labels are supplementary.
- **Synthetic Data:** Any synthetic concept or test fixture must carry the explicit marker `"SYNTHETIC — NOT AN OFFICIAL LEGAL CLASSIFICATION"`.

## 3. Initial Status
All newly created concepts default to `status: PROPOSED` (or `DRAFT`) and `review_status: PENDING_HUMAN_REVIEW`.
