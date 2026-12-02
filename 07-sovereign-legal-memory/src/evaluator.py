"""
Retrieval Evaluation Framework.
Computes Precision@K, Recall@K, MRR, MAP, NDCG@K, Latency, Provenance Completeness,
Temporal Correctness, and Citation Validity across independent and combined channels.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List

import duckdb

from src.retrieval_orchestrator import RetrievalOrchestrator


def precision_at_k(retrieved: List[str], relevant: List[str], k: int) -> float:
    if k <= 0:
        return 0.0
    top = retrieved[:k]
    rel_set = set(relevant)
    return sum(1 for r in top if r in rel_set) / k


def recall_at_k(retrieved: List[str], relevant: List[str], k: int) -> float:
    if not relevant:
        return 0.0
    top = retrieved[:k]
    rel_set = set(relevant)
    return sum(1 for r in top if r in rel_set) / len(rel_set)


def reciprocal_rank(retrieved: List[str], relevant: List[str]) -> float:
    rel_set = set(relevant)
    for idx, r in enumerate(retrieved, start=1):
        if r in rel_set:
            return 1.0 / idx
    return 0.0


def average_precision(retrieved: List[str], relevant: List[str]) -> float:
    if not relevant:
        return 0.0
    rel_set = set(relevant)
    hits = 0
    sum_prec = 0.0
    for idx, r in enumerate(retrieved, start=1):
        if r in rel_set:
            hits += 1
            sum_prec += hits / idx
    return sum_prec / len(rel_set)


def ndcg_at_k(retrieved: List[str], relevant: List[str], k: int) -> float:
    rel_set = set(relevant)
    dcg = 0.0
    for idx, r in enumerate(retrieved[:k], start=1):
        if r in rel_set:
            dcg += 1.0 / math.log2(idx + 1)
    ideal_hits = min(len(rel_set), k)
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, ideal_hits + 1))
    return (dcg / idcg) if idcg > 0 else 0.0


class RetrievalEvaluator:
    def __init__(self, orchestrator: RetrievalOrchestrator) -> None:
        self.orchestrator = orchestrator

    def evaluate_channel_config(
        self,
        config_name: str,
        channels: List[str],
        qrels_path: str | Path,
        k: int = 5,
    ) -> Dict[str, Any]:
        qrels = json.loads(Path(qrels_path).read_text(encoding="utf-8"))
        queries = qrels["queries"]

        p_list, r_list, mrr_list, ap_list, ndcg_list = [], [], [], [], []
        lat_list, prov_list, cit_list, temp_list = [], [], [], []

        for q in queries:
            res = self.orchestrator.retrieve(q["query"], top_k=k, channels=channels)
            ret_ids = [c["memory_id"] for c in res["ranked_candidates"]]
            rel_ids = q["relevant_memory_ids"]

            p_list.append(precision_at_k(ret_ids, rel_ids, k))
            r_list.append(recall_at_k(ret_ids, rel_ids, k))
            mrr_list.append(reciprocal_rank(ret_ids, rel_ids))
            ap_list.append(average_precision(ret_ids, rel_ids))
            ndcg_list.append(ndcg_at_k(ret_ids, rel_ids, k))
            lat_list.append(res["latency_ms"])
            prov_list.append(res["structured_context"]["verification_summary"]["completeness_ratio"])
            cit_list.append(res["answer_record"]["citation_validation"]["citation_validity_rate"])
            temp_list.append(1.0 if res["structured_context"]["historical_legal_context"] else 0.0)

        n = max(1, len(queries))
        return {
            "config_name": config_name,
            "channels": channels,
            "query_count": len(queries),
            "precision_at_k": round(sum(p_list) / n, 4),
            "recall_at_k": round(sum(r_list) / n, 4),
            "mrr": round(sum(mrr_list) / n, 4),
            "map": round(sum(ap_list) / n, 4),
            "ndcg_at_k": round(sum(ndcg_list) / n, 4),
            "avg_latency_ms": round(sum(lat_list) / n, 3),
            "provenance_completeness": round(sum(prov_list) / n, 4),
            "citation_validity": round(sum(cit_list) / n, 4),
            "temporal_coverage": round(sum(temp_list) / n, 4),
        }

    def run_benchmark_suite(self, qrels_path: str | Path, duckdb_path: Optional[str | Path] = None) -> List[Dict[str, Any]]:
        configs = [
            ("1_lexical_baseline", ["lexical"]),
            ("2_metadata_only", ["metadata"]),
            ("3_semantic_tfidf_local", ["semantic"]),
            ("4_hybrid_lex_meta_sem", ["lexical", "metadata", "semantic"]),
            ("5_graph_enhanced_hybrid", ["lexical", "metadata", "semantic", "graph"]),
        ]
        results = [self.evaluate_channel_config(name, chs, qrels_path, k=5) for name, chs in configs]

        if duckdb_path:
            db_file = Path(duckdb_path)
            db_file.parent.mkdir(parents=True, exist_ok=True)
            con = duckdb.connect(str(db_file))
            sql_schema = (Path(__file__).resolve().parent.parent / "database" / "duckdb" / "analytics.sql").read_text(encoding="utf-8")
            con.execute(sql_schema)
            for idx, r in enumerate(results, start=1):
                con.execute(
                    """
                    INSERT OR REPLACE INTO eval_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    """,
                    [
                        f"EVAL-{idx:03d}-{r['config_name']}",
                        r["config_name"],
                        r["precision_at_k"],
                        r["recall_at_k"],
                        r["mrr"],
                        r["map"],
                        r["ndcg_at_k"],
                        r["avg_latency_ms"],
                        r["provenance_completeness"],
                        r["temporal_coverage"],
                        r["citation_validity"],
                    ],
                )
            con.close()
        return results
