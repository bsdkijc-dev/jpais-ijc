"""
Context Assembler: builds the 10-part structured legal context before answer generation.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List

from context_engine.conflict_detector import detect_conflicts_and_gaps
from context_engine.evidence_selector import select_and_separate_evidence
from context_engine.provenance_checker import check_provenance
from context_engine.temporal_checker import check_temporal_context
from src.memory_manager import MemoryManager
from src.temporal_retriever import TemporalRetriever


def assemble_legal_context(
    manager: MemoryManager,
    temporal_retriever: TemporalRetriever,
    query_plan: Dict[str, Any],
    ranked_candidates: List[Dict[str, Any]],
    graph_paths: List[Dict[str, Any]],
) -> Dict[str, Any]:
    judgments = [r for r in ranked_candidates if r["memory_type"] == "JUDGMENT"]
    provisions = [r for r in ranked_candidates if r["memory_type"] == "LEGAL_PROVISION"]

    concept_ids = list(dict.fromkeys(r["taxonomy_concept_id"] for r in ranked_candidates if r.get("taxonomy_concept_id")))
    related_concepts: List[Dict[str, Any]] = []
    for cid in concept_ids:
        row = manager.conn.execute("SELECT * FROM taxonomy_concepts WHERE concept_id = ?", (cid,)).fetchone()
        if row:
            cdict = dict(row)
            cdict["alt_labels"] = json.loads(cdict.pop("alt_labels_json", "[]"))
            related_concepts.append(cdict)

    annotations_separated = select_and_separate_evidence(ranked_candidates)
    provenance_res = check_provenance(ranked_candidates)
    temporal_res = check_temporal_context(
        temporal_retriever,
        ranked_candidates,
        target_date=query_plan.get("parsed", {}).get("target_date"),
    )
    gaps_and_conflicts = detect_conflicts_and_gaps(ranked_candidates, query_plan)

    status_counts: Dict[str, int] = {}
    for r in ranked_candidates:
        st = r.get("verification_status", "UNKNOWN")
        status_counts[st] = status_counts.get(st, 0) + 1

    return {
        "query_interpretation": {
            "raw_query": query_plan["raw_query"],
            "normalized_query": query_plan["normalized_query"],
            "intent": query_plan["intent"],
            "parsed": query_plan["parsed"],
            "alternative_interpretations": query_plan["alternative_interpretations"],
        },
        "relevant_judgments": judgments,
        "relevant_provisions": provisions,
        "relevant_annotations": annotations_separated,
        "related_concepts": related_concepts,
        "graph_relationships": graph_paths,
        "historical_legal_context": temporal_res["applicable_provisions"],
        "temporal_warnings": temporal_res["temporal_warnings"],
        "source_provenance": provenance_res["verified_provenance"],
        "verification_summary": {
            "status_counts": status_counts,
            "provenance_complete": provenance_res["provenance_complete"],
            "completeness_ratio": provenance_res["completeness_ratio"],
        },
        "gaps_and_conflicts": gaps_and_conflicts,
    }
