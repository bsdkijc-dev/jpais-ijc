"""
Provider-Independent Answer Generation Interface.
In MVP mode, operates strictly in retrieval-grounded mode with zero external LLM calls.
"""
from __future__ import annotations

from typing import Any, Dict, Protocol


class AnswerGeneratorProtocol(Protocol):
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]: ...


class RetrievalGroundedGenerator:
    """Zero-LLM deterministic generator that structures verified context into evidence-grounded statements."""

    mode = "RETRIEVAL_GROUNDED_NO_LLM"

    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        verified_statements = []
        unverified_info = []

        for j in context.get("relevant_judgments", []):
            entry = {
                "statement": j["summary"],
                "memory_id": j["memory_id"],
                "source_document_id": j["source_document_id"],
                "source_passage_id": j.get("source_passage_id"),
                "source_hash": j["source_hash"],
                "verification_status": j["verification_status"],
            }
            if j["verification_status"] in {"VERIFIED", "VERIFIED_WITH_CORRECTIONS"}:
                verified_statements.append(entry)
            else:
                unverified_info.append(entry)

        for p in context.get("relevant_provisions", []):
            entry = {
                "statement": p["summary"],
                "memory_id": p["memory_id"],
                "source_document_id": p["source_document_id"],
                "source_passage_id": p.get("source_passage_id"),
                "source_hash": p["source_hash"],
                "verification_status": p["verification_status"],
            }
            if p["verification_status"] in {"VERIFIED", "VERIFIED_WITH_CORRECTIONS"}:
                verified_statements.append(entry)
            else:
                unverified_info.append(entry)

        annotations = context.get("relevant_annotations", {})
        for bucket in ("legal_issues", "judicial_findings", "judicial_reasoning", "judicial_conclusions", "evidentiary_material"):
            for item in annotations.get(bucket, []):
                entry = {
                    "statement": item["summary"],
                    "role": bucket,
                    "memory_id": item["memory_id"],
                    "source_document_id": item["source_document_id"],
                    "source_passage_id": item.get("source_passage_id"),
                    "source_hash": item["source_hash"],
                    "verification_status": item["verification_status"],
                }
                if item["verification_status"] in {"VERIFIED", "VERIFIED_WITH_CORRECTIONS"}:
                    verified_statements.append(entry)
                else:
                    unverified_info.append(entry)

        for item in annotations.get("ai_suggested", []) + annotations.get("disputed", []):
            unverified_info.append(
                {
                    "statement": item["summary"],
                    "memory_id": item["memory_id"],
                    "source_document_id": item["source_document_id"],
                    "source_passage_id": item.get("source_passage_id"),
                    "source_hash": item["source_hash"],
                    "verification_status": item["verification_status"],
                }
            )

        synthesis = []
        if context.get("graph_relationships"):
            synthesis.append(
                f"Graph traversal identified {len(context['graph_relationships'])} connected relationship path(s) across judgments, issues, and provisions."
            )
        if context.get("historical_legal_context"):
            synthesis.append(
                f"Temporal check identified {len(context['historical_legal_context'])} provision(s) applicable on the anchored date."
            )

        gaps = [g["description"] for g in context.get("gaps_and_conflicts", [])]
        return {
            "mode": self.mode,
            "verified_source_statements": verified_statements,
            "analytical_synthesis": synthesis,
            "unverified_information": unverified_info,
            "information_gaps": gaps,
        }
