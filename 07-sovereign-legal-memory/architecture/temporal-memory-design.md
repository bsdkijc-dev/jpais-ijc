# Temporal Legal Memory Design

## 1. Core Temporal Model
Each legal provision and taxonomy concept version stores:
- `provision_id` / `concept_id`
- `instrument_code` (e.g., `UU-SYNTH-2001`)
- `valid_from` (ISO-8601 `YYYY-MM-DD`, or `null` if unknown)
- `valid_until` (ISO-8601 `YYYY-MM-DD`, or `null` if currently in force)
- `temporal_status`: `IN_FORCE`, `AMENDED`, `REPEALED`, `REPLACED`, `TRANSITIONAL`, or `UNCERTAIN`
- `successor_id` / `predecessor_id`
- `transitional_note`

## 2. Evaluation Rules
Given a target date $T$ (either explicit in the query or the `decision_date` of a retrieved judgment):
- If `valid_from` is `null`, return `UNCERTAIN`.
- If `valid_from <= T` and (`valid_until is None` or `T <= valid_until`), the provision is `APPLICABLE_ON_DATE`.
- If `T > valid_until`, the provision is `SUPERSEDED_BEFORE_DATE` (unless covered by a verified transitional provision).
- If `T < valid_from`, the provision is `NOT_YET_IN_FORCE_ON_DATE` (critical for preventing retroactive application of modern law to historical judgments).
