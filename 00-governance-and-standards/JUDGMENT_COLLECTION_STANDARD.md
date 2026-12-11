# Judgment Collection Standard (`GOV-001`)

**Status:** `DRAFT_PENDING_HUMAN_RATIFICATION`

- Official-source-first: only verified official court repositories or authorised public repositories may be registered as official sources.
- Mandatory pre-collection review: `robots.txt`, `Content-Signal` directives, terms of use, copyright/database rights, and WAF/rate-limit controls must be documented before collection.
- Prohibited practices: bypassing WAF (`HTTP 403`), CAPTCHAs, authentication gates, or rate limits (`HTTP 429`), and any automated AI-training scraping where `ai-train=no` is declared.
