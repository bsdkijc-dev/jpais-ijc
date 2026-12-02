# End-to-End Retrieval Flow

1. **Query Reception & Normalisation**: Clean input, expand Indonesian legal abbreviations (`UU`, `KUHPer`, `KUHP`, `PERMA`, `PN`, `PT`, `MA`, `MK`, `PMH`), preserve exact statutory citations.
2. **Intent Classification & Parsing**: Identify legal domain, court, case type, provision references, temporal anchor/period, comparison flag, and potential ambiguities.
3. **Query Decomposition & Planning**: Generate sub-queries for Lexical, Metadata, Semantic, Graph, Annotation, and Temporal channels.
4. **Parallel Channel Execution**:
   - Lexical FTS5/BM25 returns keyword & exact-phrase matches.
   - Metadata engine filters by court, domain, date range, and `source_status`.
   - Semantic engine computes cosine similarity over local TF-IDF/embedding vectors.
   - Graph engine executes bounded `1..3` hop traversals over validated relationships.
   - Temporal engine checks `valid_from` / `valid_until` against query/judgment date.
5. **Authority-Guarded Fusion**: Fuse ranks via Reciprocal Rank Fusion (RRF) or weighted fusion, then apply authority tier multipliers so `APPROVED_PUBLIC` + `VERIFIED` records cannot be outranked by `AI_SUGGESTED` records.
6. **Context Assembly & Validation**: Separate party arguments, evidence, findings, reasoning, outcomes, annotator notes, and AI suggestions; detect conflicts and gaps.
7. **Citation & Output Validation**: Verify every cited passage has a valid `source_document_id`, `source_passage_id`, and `source_hash`.
8. **Audit Logging**: Persist `retrieval_id`, query, plan, candidate scores, latency_ms, and limitations to SQLite `retrieval_audit_log`.
