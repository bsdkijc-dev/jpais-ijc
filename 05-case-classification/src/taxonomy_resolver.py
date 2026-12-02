"""Taxonomy resolver integrating with Agent 005 concepts (with compatibility stub fallback)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


DIMENSION_DIRS = {
    "legal_domain": "legal-domain",
    "case_type": "case-type",
    "legal_issue": "legal-issue",
    "legal_principle": "legal-principle",
    "procedural_stage": "procedural-stage",
    "evidence_type": "evidence-type",
    "judicial_reasoning": "judicial-reasoning",
    "outcome_remedy": "outcome-remedy",
}


@dataclass
class TaxonomyMatch:
    concept_id: str
    dimension: str
    label: str
    indonesian_label: str
    match_type: str  # EXACT_ID | EXACT_LABEL | SYNONYM | HIERARCHICAL_PARENT | UNMAPPED
    score: float
    taxonomy_version: str
    approval_status: str
    related_concepts: List[str]
    parent_id: Optional[str] = None


class TaxonomyResolver:
    """Resolves labels, synonyms, and hierarchical concepts against Agent 005 taxonomy."""

    def __init__(
        self,
        dimensions_root: str | Path | None = None,
        external_taxonomy_path: str | Path | None = None,
    ) -> None:
        base = Path(dimensions_root) if dimensions_root else Path(__file__).resolve().parent.parent / "dimensions"
        self.dimensions_root = base
        self.external_taxonomy_path = Path(external_taxonomy_path) if external_taxonomy_path else None
        self.concepts_by_id: Dict[str, Dict[str, Any]] = {}
        self.concepts_by_dimension: Dict[str, List[Dict[str, Any]]] = {}
        self.versions_by_dimension: Dict[str, str] = {}
        self.using_compatibility_stub: bool = True
        self._load_concepts()

    def _load_concepts(self) -> None:
        if self.external_taxonomy_path and self.external_taxonomy_path.exists():
            self.using_compatibility_stub = False
        for dim_key, dir_name in DIMENSION_DIRS.items():
            yaml_path = self.dimensions_root / dir_name / "concepts.yaml"
            if not yaml_path.exists():
                continue
            data = yaml.safe_load(yaml_path.read_text(encoding="utf-8")) or {}
            version = str(data.get("taxonomy_version", "0.1.0-compat"))
            self.versions_by_dimension[dim_key] = version
            dim_concepts = []
            for item in data.get("concepts", []):
                entry = dict(item)
                entry["dimension"] = dim_key
                entry["taxonomy_version"] = version
                self.concepts_by_id[entry["concept_id"]] = entry
                dim_concepts.append(entry)
            self.concepts_by_dimension[dim_key] = dim_concepts

    def get_concept(self, concept_id: str) -> Optional[Dict[str, Any]]:
        return self.concepts_by_id.get(concept_id)

    def get_taxonomy_version(self, dimension: str) -> str:
        return self.versions_by_dimension.get(dimension, "0.1.0-compat")

    def resolve(self, query: str, dimension: Optional[str] = None) -> Optional[TaxonomyMatch]:
        """Resolve an ID, exact label, or synonym. Never treats related concepts as equivalent."""
        q_norm = query.strip().lower()
        if not q_norm:
            return None

        # 1. Exact concept ID
        if query in self.concepts_by_id:
            c = self.concepts_by_id[query]
            if dimension is None or c["dimension"] == dimension:
                return self._to_match(c, "EXACT_ID", 1.0)

        pool = (
            self.concepts_by_dimension.get(dimension, [])
            if dimension
            else list(self.concepts_by_id.values())
        )

        # 2. Exact English or Indonesian label
        for c in pool:
            if q_norm in (c.get("label", "").lower(), c.get("indonesian_label", "").lower()):
                return self._to_match(c, "EXACT_LABEL", 0.98)

        # 3. Synonym match
        for c in pool:
            for syn in c.get("synonyms", []):
                if syn.lower() == q_norm or syn.lower() in q_norm:
                    return self._to_match(c, "SYNONYM", 0.88)

        return None

    def get_related_suggestions(self, concept_id: str) -> List[Dict[str, Any]]:
        """Return related concepts explicitly marked as non-equivalent suggestions."""
        c = self.concepts_by_id.get(concept_id)
        if not c:
            return []
        suggestions = []
        for rel_id in c.get("related_concepts", []):
            rel = self.concepts_by_id.get(rel_id)
            if rel:
                suggestions.append(
                    {
                        "taxonomy_concept_id": rel["concept_id"],
                        "label": rel["label"],
                        "relationship": "RELATED_NOT_EQUIVALENT",
                    }
                )
        return suggestions

    def get_parent(self, concept_id: str) -> Optional[Dict[str, Any]]:
        c = self.concepts_by_id.get(concept_id)
        if not c or not c.get("parent_id"):
            return None
        return self.concepts_by_id.get(c["parent_id"])

    def list_concepts(self, dimension: str) -> List[Dict[str, Any]]:
        return list(self.concepts_by_dimension.get(dimension, []))

    def _to_match(self, c: Dict[str, Any], match_type: str, score: float) -> TaxonomyMatch:
        return TaxonomyMatch(
            concept_id=c["concept_id"],
            dimension=c["dimension"],
            label=c["label"],
            indonesian_label=c.get("indonesian_label", ""),
            match_type=match_type,
            score=score,
            taxonomy_version=c.get("taxonomy_version", "0.1.0-compat"),
            approval_status=c.get("approval_status", "COMPATIBILITY_STUB"),
            related_concepts=list(c.get("related_concepts", [])),
            parent_id=c.get("parent_id"),
        )
