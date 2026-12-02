"""
Response Builder: packages retrieval results, structured context, grounded statements,
and citation validation into the canonical Answer Record.
"""
from __future__ import annotations

from typing import Any, Dict

from answer_engine.citation_validator import validate_citations
from answer_engine.generation_interface import RetrievalGroundedGenerator
from src.memory_manager import MemoryManager


def build_grounded_response(
    manager: MemoryManager,
    retrieval_id: str,
    context: Dict[str, Any],
) -> Dict[str, Any]:
    generator = RetrievalGroundedGenerator()
    draft = generator.generate(context)
    cit_check = validate_citations(manager, draft)
    return {
        "retrieval_id": retrieval_id,
        "generation_mode": draft["mode"],
        "verified_source_statements": draft["verified_source_statements"],
        "analytical_synthesis": draft["analytical_synthesis"],
        "unverified_information": draft["unverified_information"],
        "information_gaps": draft["information_gaps"],
        "citation_validation": cit_check,
    }
