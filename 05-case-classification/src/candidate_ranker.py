"""Multi-method candidate fusion and ranking across classification approaches."""

from __future__ import annotations

from typing import Any, Dict, List

from src.models import AlternativeCandidate, ClassificationMethod


METHOD_PRIORITY = {
    ClassificationMethod.ANNOTATION_ASSISTED.value: 1.00,
    ClassificationMethod.RULE_BASED.value: 0.95,
    ClassificationMethod.TAXONOMY_BASED.value: 0.90,
    ClassificationMethod.TEXT_ASSISTED.value: 0.80,
    ClassificationMethod.MACHINE_LEARNING.value: 0.75,
}


class CandidateRanker:
    """Ranks and fuses candidates per dimension while preserving alternative hypotheses."""

    def rank(self, candidates: List[Dict[str, Any]], multi_label: bool = True) -> Dict[str, Any]:
        if not candidates:
            return {"primary": [], "alternatives": [], "disagreement": False}

        # Aggregate highest-scoring entry per concept_id
        by_concept: Dict[str, Dict[str, Any]] = {}
        distinct_top_by_method: Dict[str, str] = {}

        for cand in candidates:
            cid = cand["taxonomy_concept_id"]
            method = cand["method"]
            weighted = float(cand["score"]) * METHOD_PRIORITY.get(method, 0.75)
            cand_copy = dict(cand)
            cand_copy["weighted_score"] = round(weighted, 4)

            if method not in distinct_top_by_method:
                distinct_top_by_method[method] = cid

            if cid not in by_concept or cand_copy["weighted_score"] > by_concept[cid]["weighted_score"]:
                by_concept[cid] = cand_copy

        ranked = sorted(by_concept.values(), key=lambda x: x["weighted_score"], reverse=True)
        disagreement = len(set(distinct_top_by_method.values())) > 1

        if multi_label:
            # Keep all strong candidates (>= 0.60 weighted score, or at least top 1)
            primary = [c for c in ranked if c["weighted_score"] >= 0.60] or [ranked[0]]
            primary_ids = {c["taxonomy_concept_id"] for c in primary}
            alternatives = [
                AlternativeCandidate(
                    taxonomy_concept_id=c["taxonomy_concept_id"],
                    label=c["label"],
                    score=float(c["score"]),
                    method=c["method"],
                )
                for c in ranked
                if c["taxonomy_concept_id"] not in primary_ids
            ][:5]
        else:
            primary = [ranked[0]]
            alternatives = [
                AlternativeCandidate(
                    taxonomy_concept_id=c["taxonomy_concept_id"],
                    label=c["label"],
                    score=float(c["score"]),
                    method=c["method"],
                )
                for c in ranked[1:6]
            ]

        return {
            "primary": primary,
            "alternatives": alternatives,
            "disagreement": disagreement,
            "method_tops": distinct_top_by_method,
        }
