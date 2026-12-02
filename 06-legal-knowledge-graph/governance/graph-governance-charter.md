# Graph Governance Charter — JPAIS-IJC `06-legal-knowledge-graph`

**Version:** 1.0.0  
**Effective Date:** 2026-12-02  
**Applies To:** `jpais-ijc/06-legal-knowledge-graph/`

## 1. Purpose
This charter establishes the sovereign, source-grounded, human-governed engineering rules for the Indonesia Judicial Corpus (JPAIS-IJC) Legal Knowledge Graph.

## 2. Core Principles
1. **Source-Grounded Knowledge:** Every substantive legal assertion (node or relationship) must be traceable to a `SourcePassage`, verified `Annotation`, official legal instrument, or documented metadata record.
2. **Typed Relationships:** Generic relationships such as `RELATED_TO` are prohibited where a specific typed relationship (e.g., `CITES_PROVISION`, `ADDRESSES_ISSUE`, `SUPPORTS_PROPOSITION`) is applicable.
3. **Temporal Awareness:** Legal provisions and instruments change over time. Historical judgments must be evaluated against the law effective at the `decision_date`, never assumed to be governed by current law.
4. **Provenance Preservation:** Every substantive node and relationship carries provenance (`source_document_id`, `source_hash`, `assertion_origin`, `verification_status`, `created_at`).
5. **Human Governance:** AI-generated candidates (`AI_SUGGESTED`) must remain unverified (`PENDING_HUMAN_REVIEW` / `UNVERIFIED`) until explicitly approved by a qualified human reviewer.
6. **Non-Destructive Integration:** Upstream modules (`00`–`05`) are referenced by stable identifiers; original files are never overwritten or deleted.
7. **Sovereign Local-First Security:** No paid APIs, no external LLM calls, no hardcoded credentials, and no unapproved cloud transmission.
