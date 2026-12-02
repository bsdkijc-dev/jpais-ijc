# Graph Quality Policy

## 1. Validation Severity Levels
- **BLOCKING_ERROR:** Prevents release/publication approval (e.g., duplicate stable IDs, missing required properties, invalid relationship types, broken references, `AI_SUGGESTED` marked `VERIFIED`, allegation converted to `JUDICIALLY_ESTABLISHED`, invalid temporal intervals, restricted `P2+` data in public export).
- **WARNING:** Requires review (e.g., orphan nodes, missing `source_passage_id` on substantive assertion, incomplete passage-level coordinates).
- **INFO:** Descriptive metric or coverage note (e.g., unused `TaxonomyConcept` nodes).

## 2. Documented Quality Score Formula
Graph Quality Score (`0.0` to `100.0`) is computed transparently by `src/graph_validator.py`:
- Starts at `100.0`.
- Deducts `10.0` per `BLOCKING_ERROR` (floored at `0.0` if any blocking error exists for release-readiness; raw score reported alongside release-gate `PASS`/`FAIL`).
- Deducts `2.0` per `WARNING` (capped at `30.0` total warning deduction).
- `INFO` items carry `0.0` penalty.
