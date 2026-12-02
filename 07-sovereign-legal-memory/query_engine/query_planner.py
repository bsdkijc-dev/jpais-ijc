"""
Query Planner: combines normalisation, intent classification, parsing, decomposition,
and ambiguity preservation into an executable retrieval plan.
"""
from __future__ import annotations

from typing import Any, Dict

from query_engine.intent_classifier import classify_intent, detect_ambiguities
from query_engine.query_decomposer import decompose_query
from query_engine.query_normaliser import normalize_query
from query_engine.query_parser import parse_query


def build_query_plan(query: str) -> Dict[str, Any]:
    norm = normalize_query(query)
    parsed = parse_query(query)
    intent = classify_intent(query)
    ambiguities = detect_ambiguities(query, parsed)
    subqueries = decompose_query(norm, parsed, intent)
    return {
        "raw_query": norm["raw_query"],
        "normalized_query": norm["normalized_query"],
        "intent": intent,
        "parsed": parsed,
        "subqueries": subqueries,
        "ambiguities": ambiguities,
        "alternative_interpretations": (
            ["Evaluate under historical statutory regime", "Evaluate under current statutory regime"]
            if not parsed.get("target_date")
            else [f"Anchored to date {parsed['target_date']}"]
        ),
    }
