"""Information retrieval metrics: Precision@K, Recall@K, MRR, MAP, NDCG, duplicate rate."""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np


def precision_at_k(retrieved: Sequence[str], relevant: set[str], k: int) -> float:
    if k <= 0:
        return 0.0
    top_k = list(retrieved[:k])
    if not top_k:
        return 0.0
    hits = sum(1 for doc_id in top_k if doc_id in relevant)
    return hits / len(top_k)


def recall_at_k(retrieved: Sequence[str], relevant: set[str], k: int) -> float:
    if not relevant:
        return 0.0
    top_k = set(retrieved[:k])
    return len(top_k & relevant) / len(relevant)


def reciprocal_rank(retrieved: Sequence[str], relevant: set[str]) -> float:
    for idx, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant:
            return 1.0 / idx
    return 0.0


def average_precision(retrieved: Sequence[str], relevant: set[str]) -> float:
    if not relevant:
        return 0.0
    hits = 0
    sum_prec = 0.0
    seen: set[str] = set()
    for idx, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant and doc_id not in seen:
            seen.add(doc_id)
            hits += 1
            sum_prec += hits / idx
    return sum_prec / len(relevant)


def ndcg_at_k(retrieved: Sequence[str], relevance_grades: dict[str, float], k: int) -> float:
    top_k = list(retrieved[:k])
    if not top_k or not relevance_grades:
        return 0.0
    dcg = 0.0
    for idx, doc_id in enumerate(top_k, start=1):
        rel = relevance_grades.get(doc_id, 0.0)
        dcg += (2**rel - 1) / math.log2(idx + 1)
    ideal_rels = sorted(relevance_grades.values(), reverse=True)[:k]
    idcg = sum((2**rel - 1) / math.log2(idx + 1) for idx, rel in enumerate(ideal_rels, start=1))
    return (dcg / idcg) if idcg > 0 else 0.0


def compute_retrieval_suite(
    queries_results: list[dict],
    k: int = 5,
) -> dict[str, float]:
    if not queries_results:
        return {
            "precision_at_k": 0.0,
            "recall_at_k": 0.0,
            "mrr": 0.0,
            "map": 0.0,
            "ndcg_at_k": 0.0,
            "duplicate_retrieval_rate": 0.0,
        }
    p_list, r_list, rr_list, ap_list, ndcg_list, dup_list = [], [], [], [], [], []
    for item in queries_results:
        ret = item.get("retrieved_ids", [])
        rel_set = set(item.get("relevant_ids", []))
        grades = item.get("relevance_grades") or {rid: 1.0 for rid in rel_set}
        p_list.append(precision_at_k(ret, rel_set, k))
        r_list.append(recall_at_k(ret, rel_set, k))
        rr_list.append(reciprocal_rank(ret, rel_set))
        ap_list.append(average_precision(ret, rel_set))
        ndcg_list.append(ndcg_at_k(ret, grades, k))
        dup_rate = (len(ret) - len(set(ret))) / len(ret) if ret else 0.0
        dup_list.append(dup_rate)

    return {
        "precision_at_k": round(float(np.mean(p_list)), 4),
        "recall_at_k": round(float(np.mean(r_list)), 4),
        "mrr": round(float(np.mean(rr_list)), 4),
        "map": round(float(np.mean(ap_list)), 4),
        "ndcg_at_k": round(float(np.mean(ndcg_list)), 4),
        "duplicate_retrieval_rate": round(float(np.mean(dup_list)), 4),
    }
