"""
Local-First Semantic Retrieval Engine.
Active MVP backend: Pure-Python/NumPy TF-IDF cosine similarity (zero external downloads, zero paid APIs).
Optional scale-up: Qdrant + SentenceTransformers adapter interface (marked NOT_AVAILABLE when uninstalled).
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional

import numpy as np

from src.memory_manager import MemoryManager


class SemanticRetriever:
    def __init__(self, manager: MemoryManager, backend: str = "tfidf_numpy_local") -> None:
        self.manager = manager
        self.backend = backend
        self._vocab: Dict[str, int] = {}
        self._idf: Optional[np.ndarray] = None
        self._doc_ids: List[str] = []
        self._doc_matrix: Optional[np.ndarray] = None

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def build_index(self, include_synthetic: bool = True) -> int:
        records = [
            r
            for r in self.manager.list_memory_records(include_synthetic=include_synthetic)
            if r["verification_status"] != "REJECTED"
        ]
        if not records:
            self._doc_ids = []
            self._doc_matrix = None
            return 0

        docs_tokens = [self._tokenize(f"{r['summary']} {r.get('legal_domain') or ''} {r['content_reference']}") for r in records]
        df: Counter[str] = Counter()
        for toks in docs_tokens:
            for t in set(toks):
                df[t] += 1

        self._vocab = {term: idx for idx, term in enumerate(sorted(df.keys()))}
        n_docs = len(records)
        vocab_size = len(self._vocab)
        self._idf = np.zeros(vocab_size, dtype=np.float32)
        for term, idx in self._vocab.items():
            self._idf[idx] = math.log((1.0 + n_docs) / (1.0 + df[term])) + 1.0

        matrix = np.zeros((n_docs, vocab_size), dtype=np.float32)
        for row_i, toks in enumerate(docs_tokens):
            tf = Counter(toks)
            for term, count in tf.items():
                col_j = self._vocab.get(term)
                if col_j is not None:
                    matrix[row_i, col_j] = (1.0 + math.log(count)) * self._idf[col_j]
            norm = np.linalg.norm(matrix[row_i])
            if norm > 0:
                matrix[row_i] /= norm

        self._doc_ids = [r["memory_id"] for r in records]
        self._doc_matrix = matrix
        return n_docs

    def search(self, query_text: str, top_k: int = 10, include_synthetic: bool = True) -> List[Dict[str, Any]]:
        if self._doc_matrix is None or not self._doc_ids:
            self.build_index(include_synthetic=include_synthetic)
        if self._doc_matrix is None or self._idf is None or not self._vocab:
            return []

        q_toks = self._tokenize(query_text)
        q_tf = Counter(q_toks)
        q_vec = np.zeros(len(self._vocab), dtype=np.float32)
        for term, count in q_tf.items():
            idx = self._vocab.get(term)
            if idx is not None:
                q_vec[idx] = (1.0 + math.log(count)) * self._idf[idx]
        q_norm = np.linalg.norm(q_vec)
        if q_norm == 0:
            return []
        q_vec /= q_norm

        sims = self._doc_matrix @ q_vec
        ranked_indices = np.argsort(-sims)[:top_k]

        results: List[Dict[str, Any]] = []
        for idx in ranked_indices:
            score = float(sims[idx])
            if score <= 0.0:
                continue
            rec = self.manager.get_memory_record(self._doc_ids[int(idx)])
            if rec:
                rec["semantic_score"] = round(score, 4)
                rec["retrieval_channel"] = "SEMANTIC_TFIDF_LOCAL"
                results.append(rec)
        return results

    @staticmethod
    def qdrant_adapter_status() -> Dict[str, Any]:
        try:
            __import__("qdrant_client")
            return {"available": True, "backend": "qdrant_client"}
        except ImportError:
            return {
                "available": False,
                "backend": "qdrant_client",
                "status": "NOT_INSTALLED",
                "fallback": "tfidf_numpy_local",
            }
