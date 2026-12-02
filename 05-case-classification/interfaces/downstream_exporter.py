"""Downstream exporters for Agents 007 (KG), 008 (Memory), 009 (Eval), and Transparency."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from src.database import ClassificationDatabase


class DownstreamExporter:
    """Exports verified and candidate classifications in typed JSON formats without circular deps."""

    def __init__(self, db: ClassificationDatabase) -> None:
        self.db = db

    def export_knowledge_graph_triples(self, verified_only: bool = False) -> List[Dict[str, Any]]:
        """Format classifications as typed relationships for 06-legal-knowledge-graph (Agent 007)."""
        records = self.db.fetch_classifications()
        triples: List[Dict[str, Any]] = []
        for r in records:
            if verified_only and r["review_status"] not in ("VERIFIED", "VERIFIED_WITH_CORRECTIONS"):
                continue
            triples.append(
                {
                    "subject_type": "Judgment",
                    "subject_id": r["judgment_id"],
                    "predicate": f"HAS_{r['classification_dimension'].upper()}",
                    "object_type": "TaxonomyConcept",
                    "object_id": r["taxonomy_concept_id"],
                    "object_label": r["predicted_label"],
                    "classification_id": r["classification_id"],
                    "review_status": r["review_status"],
                    "confidence_type": r["confidence_type"],
                    "confidence_score": r["confidence_score"],
                    "is_synthetic": bool(r["is_synthetic"]),
                }
            )
        return triples

    def export_sovereign_memory_bundle(self) -> List[Dict[str, Any]]:
        """Format source-grounded metadata for 07-sovereign-legal-memory."""
        records = self.db.fetch_classifications()
        return [
            {
                "classification_id": r["classification_id"],
                "judgment_id": r["judgment_id"],
                "metadata_id": r["metadata_id"],
                "dimension": r["classification_dimension"],
                "taxonomy_concept_id": r["taxonomy_concept_id"],
                "label": r["predicted_label"],
                "review_status": r["review_status"],
                "explanation": r["explanation"],
                "is_synthetic": bool(r["is_synthetic"]),
            }
            for r in records
        ]

    def write_json_export(self, output_path: str | Path, verified_only: bool = False) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "module": "05-case-classification",
            "version": "1.0.0",
            "knowledge_graph_triples": self.export_knowledge_graph_triples(verified_only=verified_only),
            "sovereign_memory_records": self.export_sovereign_memory_bundle(),
        }
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return out
