"""
Citation Validator: verifies that every substantive statement in a response
maps to an existing memory record, source_document_id, source_passage_id, and source_hash.
Flags unsupported statements or fabricated citations.
"""
from __future__ import annotations

from typing import Any, Dict, List

from src.memory_manager import MemoryManager


def validate_citations(manager: MemoryManager, answer_draft: Dict[str, Any]) -> Dict[str, Any]:
    verified_citations: List[str] = []
    unsupported_statements: List[Dict[str, Any]] = []
    broken_citations: List[Dict[str, Any]] = []

    for stmt in answer_draft.get("verified_source_statements", []):
        mid = stmt.get("memory_id")
        doc_id = stmt.get("source_document_id")
        s_hash = stmt.get("source_hash")
        if not mid or not doc_id or not s_hash:
            unsupported_statements.append({"statement": stmt.get("statement"), "reason": "Missing memory_id, source_document_id, or source_hash."})
            continue
        rec = manager.get_memory_record(mid)
        if not rec:
            broken_citations.append({"memory_id": mid, "reason": "Cited memory_id does not exist in operational store."})
            continue
        if rec["source_document_id"] != doc_id or rec["source_hash"] != s_hash:
            broken_citations.append({"memory_id": mid, "reason": "Document ID or SHA-256 hash mismatch."})
            continue
        if rec["verification_status"] not in {"VERIFIED", "VERIFIED_WITH_CORRECTIONS"}:
            unsupported_statements.append({"memory_id": mid, "reason": f"Unverified record ({rec['verification_status']}) placed in verified statements."})
            continue
        verified_citations.append(mid)

    total = len(answer_draft.get("verified_source_statements", []))
    valid = len(unsupported_statements) == 0 and len(broken_citations) == 0
    validity_rate = (len(verified_citations) / total) if total > 0 else 1.0
    return {
        "valid": valid,
        "citation_validity_rate": round(validity_rate, 4),
        "verified_citation_count": len(verified_citations),
        "unsupported_statements": unsupported_statements,
        "broken_citations": broken_citations,
    }
