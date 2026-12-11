"""Taxonomy resolver integrating with Agent 005 concepts (with compatibility stub fallback)."""

from __future__ import annotations

import json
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

AGENT_005_CONCEPT_TYPE_TO_DIM = {
    "LEGAL_DOMAIN": "legal_domain",
    "CASE_TYPE": "case_type",
    "LEGAL_ISSUE": "legal_issue",
    "LEGAL_PRINCIPLE": "legal_principle",
    "PROCEDURAL_STAGE": "procedural_stage",
    "EVIDENCE_TYPE": "evidence_type",
    "JUDICIAL_REASONING": "judicial_reasoning",
    "REMEDY_OUTCOME": "outcome_remedy",
}

# Verified crosswalk for minor wording differences between compatibility stubs and Agent 005 v1.0.0
EXPLICIT_STUB_TO_AGENT005 = {
    "TAX-CTYPE-PERDATA-GUGATAN": "JPAIS-TAX-000012",
    "TAX-CTYPE-TUN-GUGATAN": "JPAIS-TAX-000013",
    "TAX-ISS-UNLAWFUL-ACT": "JPAIS-TAX-000016",
    "TAX-OUT-INADMISSIBLE": "JPAIS-TAX-000033",
    "TAX-OUT-COMPENSATION": "JPAIS-TAX-000032",
    "TAX-STG-FIRST-INSTANCE": "JPAIS-TAX-000021",
    "TAX-STG-APPEAL": "JPAIS-TAX-000022",
    "TAX-STG-CASSATION": "JPAIS-TAX-000023",
    "TAX-STG-JUDICIAL-REVIEW": "JPAIS-TAX-000024",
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
        auto_discover: bool = False,
    ) -> None:
        base = Path(dimensions_root) if dimensions_root else Path(__file__).resolve().parent.parent / "dimensions"
        self.dimensions_root = base
        if external_taxonomy_path is not None:
            self.external_taxonomy_path: Optional[Path] = Path(external_taxonomy_path)
        elif auto_discover:
            candidate = Path(__file__).resolve().parent.parent.parent / "04-legal-taxonomy" / "data" / "exports" / "taxonomy.json"
            self.external_taxonomy_path = candidate if candidate.exists() else None
        else:
            self.external_taxonomy_path = None

        self.concepts_by_id: Dict[str, Dict[str, Any]] = {}
        self.concepts_by_dimension: Dict[str, List[Dict[str, Any]]] = {}
        self.versions_by_dimension: Dict[str, str] = {}
        self.using_compatibility_stub: bool = True
        self.agent_005_connected: bool = False
        self.agent_005_version: Optional[str] = None
        self.agent_005_concepts_by_id: Dict[str, Dict[str, Any]] = {}
        self.stub_to_agent005: Dict[str, str] = {}
        self.agent005_to_stub: Dict[str, str] = {}
        self._load_concepts()

    def _load_concepts(self) -> None:
        # 1. Load compatibility stub definitions (always loaded first for fallback coverage & synonyms)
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

        # 2. If Agent 005 taxonomy.json is present, load canonical JPAIS-TAX-* concepts and build crosswalk
        if self.external_taxonomy_path and self.external_taxonomy_path.exists():
            self._load_agent005_taxonomy(self.external_taxonomy_path)

    def _load_agent005_taxonomy(self, taxonomy_path: Path) -> None:
        payload = json.loads(taxonomy_path.read_text(encoding="utf-8"))
        self.using_compatibility_stub = False
        self.agent_005_connected = True
        self.agent_005_version = str(payload.get("taxonomy_version", "1.0.0"))

        raw_concepts = payload.get("concepts", [])
        by_label: Dict[str, Dict[str, Any]] = {}
        for raw in raw_concepts:
            if raw.get("concept_type") == "SYNTHETIC_EXAMPLE" or raw.get("is_synthetic"):
                continue
            dim_key = AGENT_005_CONCEPT_TYPE_TO_DIM.get(raw.get("concept_type", ""))
            if not dim_key:
                continue
            status = raw.get("status", "PROPOSED")
            rev = raw.get("review_status", "PENDING_HUMAN_REVIEW")
            broader = raw.get("broader_concept_ids", []) or []
            entry = {
                "concept_id": raw["concept_id"],
                "scheme_id": raw.get("scheme_id"),
                "dimension": dim_key,
                "label": raw.get("english_label") or raw["preferred_label"],
                "indonesian_label": raw["preferred_label"],
                "synonyms": list(raw.get("alternative_labels", []) or []),
                "related_concepts": list(raw.get("related_concept_ids", []) or []),
                "parent_id": broader[0] if broader else None,
                "taxonomy_version": str(raw.get("taxonomy_version", self.agent_005_version)),
                "status": status,
                "review_status": rev,
                "approval_status": f"{status} ({rev})",
                "source": "AGENT_005",
            }
            self.agent_005_concepts_by_id[entry["concept_id"]] = entry
            self.concepts_by_id[entry["concept_id"]] = entry
            self.concepts_by_dimension.setdefault(dim_key, []).append(entry)
            self.versions_by_dimension[dim_key] = entry["taxonomy_version"]

            for lbl in (entry["label"], entry["indonesian_label"]):
                if lbl and lbl.strip():
                    by_label[lbl.strip().lower()] = entry

        # Build crosswalk between stub IDs and Agent 005 canonical IDs
        for stub_id, stub in list(self.concepts_by_id.items()):
            if stub.get("source") == "AGENT_005":
                continue
            target_id = EXPLICIT_STUB_TO_AGENT005.get(stub_id)
            if not target_id:
                en = stub.get("label", "").strip().lower()
                id_ = stub.get("indonesian_label", "").strip().lower()
                hit = by_label.get(id_) or by_label.get(en)
                if hit and hit["dimension"] == stub["dimension"]:
                    target_id = hit["concept_id"]
            if target_id and target_id in self.agent_005_concepts_by_id:
                self.stub_to_agent005[stub_id] = target_id
                self.agent005_to_stub[target_id] = stub_id
                # Enrich Agent 005 concept with stub synonyms for better recall without altering canonical label/status
                a005_entry = self.agent_005_concepts_by_id[target_id]
                merged_syns = list(dict.fromkeys(a005_entry["synonyms"] + stub.get("synonyms", [])))
                a005_entry["synonyms"] = merged_syns

    def resolve_canonical_id(self, concept_id: str) -> str:
        """Return Agent 005 JPAIS-TAX-* ID if mapped, otherwise the original ID."""
        return self.stub_to_agent005.get(concept_id, concept_id)

    def get_integration_summary(self) -> Dict[str, Any]:
        stub_only = [
            cid
            for cid, c in self.concepts_by_id.items()
            if c.get("source") != "AGENT_005" and cid not in self.stub_to_agent005
        ]
        return {
            "agent_005_connected": self.agent_005_connected,
            "using_compatibility_stub": self.using_compatibility_stub,
            "agent_005_version": self.agent_005_version,
            "agent_005_concepts_loaded": len(self.agent_005_concepts_by_id),
            "mapped_stub_count": len(self.stub_to_agent005),
            "stub_only_fallback_count": len(stub_only),
            "total_concepts_indexed": len(self.concepts_by_id),
        }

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
        # Prefer Agent 005 concepts over compatibility stubs when both match
        ordered_pool = sorted(pool, key=lambda x: 0 if x.get("source") == "AGENT_005" else 1)

        # 2. Exact English or Indonesian label
        for c in ordered_pool:
            if q_norm in (c.get("label", "").lower(), c.get("indonesian_label", "").lower()):
                return self._to_match(c, "EXACT_LABEL", 0.98)

        # 3. Synonym match
        for c in ordered_pool:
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
