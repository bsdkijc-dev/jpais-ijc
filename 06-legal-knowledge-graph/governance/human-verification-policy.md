# Human Verification Policy

## 1. Separation of Candidate vs. Verified Knowledge
- Any node or relationship with `assertion_origin == "AI_SUGGESTED"` or `"RULE_BASED_EXTRACTED"` must enter the graph with `verification_status == "PENDING_HUMAN_REVIEW"` or `"UNVERIFIED"`.
- Automated pipelines are strictly prohibited from setting `verification_status = "VERIFIED"` on AI-suggested assertions.
- Factual propositions (`FactualProposition`) must preserve `fact_category` (`ALLEGED`, `ADMITTED`, `DISPUTED`, `EVIDENTIARY`, `JUDICIALLY_ESTABLISHED`, `ANNOTATOR_INTERPRETATION`, `AI_SUGGESTED`). An `ALLEGED` fact cannot be promoted to `JUDICIALLY_ESTABLISHED` without a `JudicialFinding` grounded in a `SourcePassage`.
- Evidence (`EvidenceItem`) must preserve `evidentiary_status` (`MENTIONED`, `SUBMITTED`, `ADMITTED`, `CHALLENGED`, `ASSESSED`, `REJECTED`). Mention in a judgment does not imply judicial acceptance.
