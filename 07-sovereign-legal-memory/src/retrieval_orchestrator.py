"""
End-to-End Sovereign Legal Memory Retrieval Orchestrator.
Coordinates Query Engine -> Multi-Channel Retrieval -> Fusion -> Context Assembly ->
Citation Validation -> Audit Logging.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from answer_engine.output_validator import validate_output
from answer_engine.response_builder import build_grounded_response
from context_engine.context_assembler import assemble_legal_context
from context_engine.context_validator import validate_context
from query_engine.query_planner import build_query_plan
from src.graph_retriever import GraphRetriever
from src.lexical_retriever import LexicalRetriever
from src.memory_manager import MemoryManager
from src.ranking_engine import RankingEngine
from src.semantic_retriever import SemanticRetriever
from src.temporal_retriever import TemporalRetriever


class RetrievalOrchestrator:
    def __init__(self, manager: MemoryManager) -> None:
        self.manager = manager
        self.lexical = LexicalRetriever(manager)
        self.semantic = SemanticRetriever(manager)
        self.graph = GraphRetriever(manager)
        self.temporal = TemporalRetriever(manager)
        self._seq = 0

    def _next_retrieval_id(self) -> str:
        row = self.manager.conn.execute(
            "SELECT COALESCE(MAX(CAST(SUBSTR(retrieval_id, 11) AS INTEGER)), 0) AS m FROM retrieval_audit_log"
        ).fetchone()
        nxt = (int(row["m"]) if row else 0) + 1
        return f"JPAIS-RET-{nxt:06d}"

    def retrieve(
        self,
        query: str,
        top_k: int = 8,
        channels: Optional[List[str]] = None,
        include_synthetic: bool = True,
        enforce_authority_guardrail: bool = True,
        legal_domain: Optional[str] = None,
        court_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()
        active_channels = channels or ["lexical", "metadata", "semantic", "graph"]
        plan = build_query_plan(query)
        subq = plan["subqueries"]

        eff_domain = legal_domain or subq["metadata_filters"].get("legal_domain")
        eff_court = court_id or subq["metadata_filters"].get("court_id")

        channel_results: Dict[str, List[Dict[str, Any]]] = {}

        if "lexical" in active_channels:
            lex_hits = self.lexical.search(
                subq["lexical_query"],
                top_k=top_k,
                legal_domain=eff_domain,
                court_id=eff_court,
                include_synthetic=include_synthetic,
            )
            # Fallback without metadata restriction if domain filter was too narrow
            if not lex_hits and (eff_domain or eff_court):
                lex_hits = self.lexical.search(
                    subq["lexical_query"],
                    top_k=top_k,
                    include_synthetic=include_synthetic,
                )
            channel_results["lexical"] = lex_hits

        if "metadata" in active_channels and (eff_domain or eff_court):
            channel_results["metadata"] = self.lexical.filter_by_metadata(
                legal_domain=eff_domain,
                court_id=eff_court,
                include_synthetic=include_synthetic,
            )[:top_k]

        if "semantic" in active_channels:
            channel_results["semantic"] = self.semantic.search(
                subq["semantic_query"],
                top_k=top_k,
                include_synthetic=include_synthetic,
            )

        graph_paths: List[Dict[str, Any]] = []
        if "graph" in active_channels:
            seed_ids: List[str] = []
            for ch in ("lexical", "semantic", "metadata"):
                for item in channel_results.get(ch, [])[:3]:
                    if item["memory_id"] not in seed_ids:
                        seed_ids.append(item["memory_id"])
            if seed_ids:
                g_out = self.graph.expand_from_memory_ids(seed_ids, max_hops=subq["max_graph_hops"])
                graph_paths = g_out["paths"]
                channel_results["graph"] = g_out["candidates"][:top_k]

        fused = RankingEngine.fuse_rrf(
            channel_results,
            enforce_authority_guardrail=enforce_authority_guardrail,
        )[:top_k]

        context = assemble_legal_context(
            manager=self.manager,
            temporal_retriever=self.temporal,
            query_plan=plan,
            ranked_candidates=fused,
            graph_paths=graph_paths,
        )
        ctx_validation = validate_context(context)

        retrieval_id = self._next_retrieval_id()
        answer_record = build_grounded_response(self.manager, retrieval_id, context)
        out_validation = validate_output(answer_record)

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        self.manager.log_retrieval(
            retrieval_id=retrieval_id,
            query_text=query,
            normalized_query=plan["normalized_query"],
            intent=plan["intent"],
            channels_used=active_channels,
            result_count=len(fused),
            latency_ms=latency_ms,
            verification_summary=context["verification_summary"],
        )

        ver_counts = context["verification_summary"]["status_counts"]
        overall_ver = "VERIFIED" if ver_counts.get("VERIFIED", 0) > 0 and ver_counts.get("DISPUTED", 0) == 0 else (
            "MIXED_OR_REVIEW_REQUIRED" if fused else "NO_EVIDENCE"
        )

        return {
            "retrieval_id": retrieval_id,
            "query": query,
            "interpretation": context["query_interpretation"],
            "retrieval_paths": graph_paths,
            "supporting_judgments": context["relevant_judgments"],
            "supporting_provisions": context["relevant_provisions"],
            "supporting_passages": [
                {
                    "memory_id": r["memory_id"],
                    "source_document_id": r["source_document_id"],
                    "source_passage_id": r.get("source_passage_id"),
                    "source_hash": r["source_hash"],
                    "content_reference": r["content_reference"],
                    "verification_status": r["verification_status"],
                    "rrf_score": r.get("rrf_score"),
                    "channels_hit": r.get("channels_hit", []),
                }
                for r in fused
            ],
            "ranked_candidates": fused,
            "structured_context": context,
            "context_validation": ctx_validation,
            "answer_record": answer_record,
            "output_validation": out_validation,
            "verification_status": overall_ver,
            "limitations": [g["description"] for g in context["gaps_and_conflicts"]],
            "latency_ms": latency_ms,
        }
