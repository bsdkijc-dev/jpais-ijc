# Annotation Confidence Standard (`ANNOTATION_CONFIDENCE_STANDARD.md`)

## Engineering Confidence Scale

| Score Range | `confidence_level` | Interpretation |
|---|---|---|
| `0.95 – 1.00` | `STRONG` | Strong, clear, unambiguous source evidence |
| `0.80 – 0.94` | `HIGH` | High confidence with limited uncertainty |
| `0.60 – 0.79` | `MODERATE` | Moderate confidence; requires careful human review |
| `0.30 – 0.59` | `WEAK` | Weak or ambiguous evidence; triggers low-confidence escalation |
| `0.00 – 0.29` | `VERY_WEAK` | Very weak or unavailable evidence; blocked from verification without new evidence |

## Mandatory Rules
1. Confidence is **not** legal correctness and **never** replaces human review.
2. Every confidence score must record `confidence_basis` explaining the signal(s) used (e.g., exact section cue match, OCR quality penalty, missing coordinates).
3. Any annotation with `confidence < 0.60` is automatically flagged for mandatory escalated human review (`escalation_reason: "LOW_CONFIDENCE"`).
