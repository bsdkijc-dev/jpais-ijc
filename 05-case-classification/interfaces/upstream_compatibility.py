"""Documented compatibility interfaces for upstream modules 00-04 (missing in local audit)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List


UPSTREAM_DEPENDENCIES = {
    "00-governance-and-standards": {
        "status": "UNRESOLVED_DEPENDENCY",
        "reason": "Directory not present in local repository audit.",
        "fallback": "Local governance/*.md policies in 05-case-classification.",
    },
    "01-public-judgment-corpus": {
        "status": "UNRESOLVED_DEPENDENCY",
        "reason": "Directory not present in local repository audit.",
        "fallback": "Synthetic pilot corpus in datasets/synthetic/pilot_judgments.json.",
    },
    "02-judgment-metadata": {
        "status": "UNRESOLVED_DEPENDENCY",
        "reason": "Directory not present in local repository audit.",
        "fallback": "Embedded metadata compatibility adapter.",
    },
    "03-legal-annotation": {
        "status": "UNRESOLVED_DEPENDENCY",
        "reason": "Directory not present in local repository audit.",
        "fallback": "Embedded annotation compatibility adapter.",
    },
    "04-legal-taxonomy": {
        "status": "UNRESOLVED_DEPENDENCY",
        "reason": "Directory not present in local repository audit.",
        "fallback": "dimensions/*/concepts.yaml compatibility stubs (0.1.0-compat).",
    },
}


def inspect_upstream_availability(repo_root: str | Path) -> Dict[str, Any]:
    root = Path(repo_root)
    report: Dict[str, Any] = {}
    for mod, info in UPSTREAM_DEPENDENCIES.items():
        exists = (root / mod).exists()
        report[mod] = {
            "present": exists,
            "status": "AVAILABLE" if exists else info["status"],
            "fallback": info["fallback"],
        }
    return report


def adapt_judgment_payload(raw_record: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize an upstream Agent 002/003/004 payload into 05-case-classification input format."""
    return {
        "judgment_id": raw_record["judgment_id"],
        "document_id": raw_record.get("document_id", f"DOC-{raw_record['judgment_id']}"),
        "metadata_id": raw_record.get("metadata_id", f"META-{raw_record['judgment_id']}"),
        "metadata": raw_record.get("metadata", {}),
        "annotations": raw_record.get("annotations", []),
        "full_text": raw_record.get("full_text", ""),
        "source_hash": raw_record.get("source_hash"),
        "is_synthetic": bool(raw_record.get("is_synthetic", False)),
        "synthetic_banner": raw_record.get("synthetic_banner", ""),
    }
