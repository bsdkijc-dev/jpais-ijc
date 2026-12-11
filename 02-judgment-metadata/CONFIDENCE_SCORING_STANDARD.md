# CONFIDENCE SCORING STANDARD

**Status:** Proposed Engineering Convention (`PENDING_GOVERNANCE_APPROVAL`)  
**Implementation:** `services/confidence_service.py`

| Score Range | Meaning |
|---|---|
| `0.95–1.00` | Clear source evidence and deterministic extraction |
| `0.80–0.94` | Strong extraction with minor uncertainty |
| `0.60–0.79` | Partial or ambiguous extraction |
| `0.30–0.59` | Weak evidence |
| `0.00–0.29` | Unreliable or unavailable |

- Confidence is **advisory only** and must never be confused with legal correctness.
- A score of `1.00` **does not** constitute human verification.
- Every confidence score must record an explicit non-empty `confidence_reason`.
