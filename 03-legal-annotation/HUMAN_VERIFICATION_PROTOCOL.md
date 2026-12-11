# Human Verification Protocol (`HUMAN_VERIFICATION_PROTOCOL.md`)

## Workflow
1. **Candidate Generation:** `AI_SUGGESTED` or `RULE_BASED_EXTRACTED` annotations enter `PENDING_HUMAN_REVIEW`.
2. **Source Evidence Check:** Reviewer confirms `source_text` exists verbatim and supports the claim.
3. **Semantic Category Check:** Reviewer verifies separation of allegation, evidence, court finding, legal rule, reasoning, and disposition.
4. **Legal Context Review:** Reviewer checks domain-specific accuracy and statutory reliance.
5. **Reviewer Decision:**
   - `CONFIRM` -> `VERIFIED` (origin updated to `HUMAN_VERIFIED`)
   - `CORRECT` -> `VERIFIED_WITH_CORRECTIONS` (preserves original AI/rule output + human correction + rationale)
   - `REJECT` -> `REJECTED`
   - `SOURCE_INSUFFICIENT` -> `INCOMPLETE`
   - `FLAG_AMBIGUITY` -> `DISPUTED`
   - `REQUEST_SECOND_REVIEW` / `ESCALATE_DISAGREEMENT` -> routed to second reviewer & `adjudication.py`

## Non-Self-Approval Rule
The same AI or rule process that generated a candidate annotation is strictly prohibited from setting `review_status` to `VERIFIED` or `VERIFIED_WITH_CORRECTIONS`.
