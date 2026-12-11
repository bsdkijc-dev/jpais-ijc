# Temporal Versioning Policy

**Status:** PROPOSED  
**Version:** 1.0.0

## 1. Temporal Dimensions
- `valid_from` / `valid_until` track when a legal concept or statutory meaning is legally applicable.
- Older judicial decisions must be classified using the terminology and statutory regime in force at the time of judgment; current definitions are never applied retrospectively without explicit legal basis.

## 2. Change Types
Supported `change_type` values:
- `INITIAL_CREATION`
- `LABEL_UPDATE`
- `DEFINITION_AMENDMENT`
- `STATUTORY_REPEAL`
- `CONCEPT_MERGE`
- `CONCEPT_SPLIT`
- `DEPRECATION`
- `REACTIVATION`
