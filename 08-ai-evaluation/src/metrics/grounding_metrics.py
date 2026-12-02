"""Answer grounding, citation precision/recall, and abstention metrics."""

from __future__ import annotations

from typing import Any


def compute_grounding_metrics(claims: list[dict[str, Any]]) -> dict[str, float]:
    if not claims:
        return {
            "citation_precision": 0.0,
            "citation_recall": 0.0,
            "claim_support_rate": 0.0,
            "unsupported_claim_rate": 0.0,
            "appropriate_abstention_rate": 1.0,
        }
    total = len(claims)
    supported = sum(1 for c in claims if c.get("supported_by_source") is True)
    unsupported = sum(1 for c in claims if c.get("supported_by_source") is False and not c.get("abstained"))
    cited_total = sum(1 for c in claims if c.get("cited_source_id"))
    cited_correct = sum(1 for c in claims if c.get("cited_source_id") and c.get("citation_valid"))
    should_abstain = [c for c in claims if c.get("no_source_exists")]
    abstained_ok = sum(1 for c in should_abstain if c.get("abstained"))

    cit_prec = cited_correct / cited_total if cited_total > 0 else 0.0
    cit_rec = cited_correct / total if total > 0 else 0.0
    abst_rate = abstained_ok / len(should_abstain) if should_abstain else 1.0

    return {
        "citation_precision": round(cit_prec, 4),
        "citation_recall": round(cit_rec, 4),
        "claim_support_rate": round(supported / total, 4),
        "unsupported_claim_rate": round(unsupported / total, 4),
        "appropriate_abstention_rate": round(abst_rate, 4),
    }
