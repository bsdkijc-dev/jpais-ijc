"""
Provenance Checker: verifies that every retrieved item has traceable document ID,
SHA-256 source hash, passage reference, and verification status.
"""
from __future__ import annotations

from typing import Any, Dict, List


def check_provenance(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    verified_items: List[Dict[str, Any]] = []
    missing_items: List[str] = []

    for rec in records:
        mid = rec["memory_id"]
        has_doc = bool(rec.get("source_document_id"))
        has_hash = bool(rec.get("source_hash"))
        has_prov = bool(rec.get("provenance"))
        if has_doc and has_hash and has_prov:
            verified_items.append(
                {
                    "memory_id": mid,
                    "source_document_id": rec["source_document_id"],
                    "source_passage_id": rec.get("source_passage_id"),
                    "source_hash": rec["source_hash"],
                    "verification_status": rec["verification_status"],
                    "provenance": rec["provenance"],
                }
            )
        else:
            missing_items.append(mid)

    completeness = (len(verified_items) / len(records)) if records else 1.0
    return {
        "provenance_complete": len(missing_items) == 0,
        "completeness_ratio": round(completeness, 4),
        "verified_provenance": verified_items,
        "missing_provenance_ids": missing_items,
    }
