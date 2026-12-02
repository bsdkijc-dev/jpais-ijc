# Retrieval Error Analysis

## Observed Limitations
1. **Small Synthetic Corpus (20 records, 6 queries)**: Metrics reflect controlled demonstration queries rather than full-scale Mahkamah Agung / MKRI corpora.
2. **Metadata-Only Baseline**: Queries without explicit domain or court tokens return empty metadata-only sets, confirming why lexical + semantic + graph fusion is required.
3. **Dense Multilingual Embeddings**: `sentence-transformers` and `qdrant_client` are not installed in this sandbox; semantic channel uses local TF-IDF/NumPy cosine fallback.
