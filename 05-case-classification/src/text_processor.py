"""Local Indonesian text normalization, tokenization, TF-IDF, and BM25 candidate ranking."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Tuple


INDONESIAN_STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "dalam",
    "atas", "oleh", "sebagai", "bahwa", "tersebut", "atau", "adalah", "ini",
    "itu", "tidak", "telah", "akan", "dapat", "secara", "para", "oleh",
}


def normalize_indonesian_text(text: str) -> str:
    """Normalize Indonesian legal text while preserving statutory numbers and abbreviations."""
    lowered = text.lower()
    lowered = re.sub(r"[\r\n\t]+", " ", lowered)
    lowered = re.sub(r"[^\w\s./-]", " ", lowered)
    lowered = re.sub(r"\s+", " ", lowered).strip()
    return lowered


def tokenize(text: str, remove_stopwords: bool = True) -> List[str]:
    norm = normalize_indonesian_text(text)
    tokens = [t.strip("./-") for t in norm.split() if t.strip("./-")]
    if remove_stopwords:
        tokens = [t for t in tokens if t not in INDONESIAN_STOPWORDS and len(t) > 1]
    return tokens


class BM25ConceptRanker:
    """Pure-Python BM25 ranker over taxonomy concept labels, Indonesian labels, and synonyms."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.docs: List[Tuple[str, str, str, List[str]]] = []  # (concept_id, dimension, label, tokens)
        self.df: Counter[str] = Counter()
        self.avgdl: float = 1.0

    def fit_concepts(self, concepts: List[Dict[str, object]]) -> None:
        self.docs = []
        self.df = Counter()
        total_len = 0
        for c in concepts:
            parts = [
                str(c.get("label", "")),
                str(c.get("indonesian_label", "")),
                " ".join(str(s) for s in c.get("synonyms", [])),
            ]
            tokens = tokenize(" ".join(parts))
            self.docs.append((str(c["concept_id"]), str(c["dimension"]), str(c["label"]), tokens))
            for tok in set(tokens):
                self.df[tok] += 1
            total_len += len(tokens)
        self.avgdl = total_len / max(len(self.docs), 1)

    def score_text(self, text: str, dimension: str | None = None, top_k: int = 5) -> List[Dict[str, object]]:
        query_tokens = tokenize(text)
        if not query_tokens or not self.docs:
            return []
        q_counts = Counter(query_tokens)
        n_docs = len(self.docs)
        results: List[Dict[str, object]] = []

        for concept_id, dim, label, doc_tokens in self.docs:
            if dimension and dim != dimension:
                continue
            dl = len(doc_tokens)
            if dl == 0:
                continue
            doc_counts = Counter(doc_tokens)
            score = 0.0
            for term in q_counts:
                if term not in doc_counts:
                    continue
                df_t = self.df[term]
                idf = math.log(1.0 + (n_docs - df_t + 0.5) / (df_t + 0.5))
                tf = doc_counts[term]
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avgdl))
                score += idf * (tf * (self.k1 + 1.0)) / denom
            if score > 0.0:
                # Normalize score into [0, 0.95] confidence estimate
                norm_score = min(0.95, 1.0 - math.exp(-0.35 * score))
                results.append(
                    {
                        "taxonomy_concept_id": concept_id,
                        "dimension": dim,
                        "label": label,
                        "raw_bm25": round(score, 4),
                        "score": round(norm_score, 4),
                    }
                )
        results.sort(key=lambda x: float(x["score"]), reverse=True)
        return results[:top_k]
