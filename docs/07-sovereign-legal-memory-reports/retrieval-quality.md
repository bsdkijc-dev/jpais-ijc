# Retrieval Quality Evaluation Report

> **Dataset Note:** Evaluated on 6 synthetic human-reviewed benchmark queries (`datasets/synthetic/eval_qrels.json`). Small synthetic dataset limitations apply.

| Configuration | P@5 | R@5 | MRR | MAP | NDCG@5 | Avg Latency (ms) | Provenance | Citation Validity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1_lexical_baseline | 0.4667 | 0.8333 | 0.8333 | 0.8194 | 0.8279 | 1.014 | 1.0000 | 1.0000 |
| 2_metadata_only | 0.2667 | 0.5139 | 0.5333 | 0.4590 | 0.4977 | 0.526 | 1.0000 | 1.0000 |
| 3_semantic_tfidf_local | 0.5333 | 1.0000 | 1.0000 | 0.9590 | 0.9838 | 0.827 | 1.0000 | 1.0000 |
| 4_hybrid_lex_meta_sem | 0.4667 | 0.8611 | 0.8667 | 0.7944 | 0.8338 | 1.186 | 1.0000 | 1.0000 |
| 5_graph_enhanced_hybrid | 0.4333 | 0.7778 | 0.8333 | 0.7778 | 0.7942 | 1.756 | 1.0000 | 1.0000 |
