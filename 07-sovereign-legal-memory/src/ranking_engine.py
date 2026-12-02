"""
Multi-Channel Retrieval Fusion & Authority Guardrail Engine.
Combines Lexical, Semantic, Metadata, Graph, and Temporal signals via RRF or weighted fusion,
while strictly enforcing that unverified/AI-suggested items cannot outrank verified primary sources.
"""
from __future__ import annotations

from typing import Any, Dict, List


AUTHORITY_TIER_PRIORITY = {
    "VERIFIED": 5,
    "VERIFIED_WITH_CORRECTIONS": 4,
    "PENDING_HUMAN_REVIEW": 3,
    "DISPUTED": 2,
    "AI_SUGGESTED": 1,
    "REJECTED": 0,
}


class RankingEngine:
    @staticmethod
    def fuse_rrf(
        channel_lists: Dict[str, List[Dict[str, Any]]],
        k: int = 60,
        enforce_authority_guardrail: bool = True,
    ) -> List[Dict[str, Any]]:
        merged: Dict[str, Dict[str, Any]] = {}
        rrf_scores: Dict[str, float] = {}
        channels_hit: Dict[str, List[str]] = {}

        for channel_name, items in channel_lists.items():
            for rank, item in enumerate(items, start=1):
                mid = item["memory_id"]
                if item.get("verification_status") == "REJECTED":
                    continue
                if mid not in merged:
                    merged[mid] = dict(item)
                    rrf_scores[mid] = 0.0
                    channels_hit[mid] = []
                rrf_scores[mid] += 1.0 / (k + rank)
                if channel_name not in channels_hit[mid]:
                    channels_hit[mid].append(channel_name)
                # Preserve individual channel scores
                for score_key in ("lexical_score", "semantic_score", "graph_score", "metadata_score"):
                    if score_key in item:
                        merged[mid][score_key] = item[score_key]

        ranked: List[Dict[str, Any]] = []
        for mid, rec in merged.items():
            ver_status = rec.get("verification_status", "PENDING_HUMAN_REVIEW")
            auth_tier = AUTHORITY_TIER_PRIORITY.get(ver_status, 1)
            rec["rrf_score"] = round(rrf_scores[mid], 6)
            rec["channels_hit"] = channels_hit[mid]
            rec["authority_tier"] = auth_tier
            ranked.append(rec)

        if enforce_authority_guardrail:
            # Verified sources (tier >= 4) strictly outrank unverified/AI-suggested (tier <= 3)
            ranked.sort(
                key=lambda x: (
                    1 if x["authority_tier"] >= 4 else 0,
                    x["authority_tier"],
                    x["rrf_score"],
                ),
                reverse=True,
            )
        else:
            ranked.sort(key=lambda x: x["rrf_score"], reverse=True)
        return ranked
