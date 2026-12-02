"""Core multi-dimensional, multi-label, source-grounded classification engine."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from src.candidate_ranker import CandidateRanker
from src.confidence_manager import ConfidenceManager
from src.database import ClassificationDatabase
from src.evidence_linker import EvidenceLinker
from src.explanation_engine import ExplanationEngine
from src.models import (
    ClassificationDimension,
    ClassificationMethod,
    ClassificationRecord,
    EvidenceRole,
    ExplanationRecord,
    PrincipleOrigin,
    ReviewStatus,
    stable_classification_id,
    stable_hash,
    utc_now_iso,
)
from src.rule_engine import RuleEngine
from src.taxonomy_resolver import TaxonomyResolver
from src.text_processor import BM25ConceptRanker


MULTI_LABEL_DIMENSIONS = {
    ClassificationDimension.LEGAL_DOMAIN.value: True,
    ClassificationDimension.CASE_TYPE.value: False,
    ClassificationDimension.LEGAL_ISSUE.value: True,
    ClassificationDimension.LEGAL_PRINCIPLE.value: True,
    ClassificationDimension.PROCEDURAL_STAGE.value: False,
    ClassificationDimension.EVIDENCE_TYPE.value: True,
    ClassificationDimension.JUDICIAL_REASONING.value: True,
    ClassificationDimension.OUTCOME_REMEDY.value: True,
}


class ClassificationEngine:
    """Orchestrates rule-based, taxonomy-based, annotation-assisted, and text-assisted classification."""

    def __init__(
        self,
        db: Optional[ClassificationDatabase] = None,
        taxonomy: Optional[TaxonomyResolver] = None,
        rules: Optional[RuleEngine] = None,
    ) -> None:
        self.db = db
        self.taxonomy = taxonomy or TaxonomyResolver()
        self.rules = rules or RuleEngine()
        self.evidence_linker = EvidenceLinker()
        self.ranker = CandidateRanker()
        self.explainer = ExplanationEngine()
        self.bm25 = BM25ConceptRanker()
        self.bm25.fit_concepts(list(self.taxonomy.concepts_by_id.values()))

    def classify_judgment(
        self,
        judgment: Dict[str, Any],
        classification_version: str = "1.0.0",
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        """Classify a single judgment across all 8 dimensions. Never auto-verifies."""
        judgment_id = judgment["judgment_id"]
        metadata = judgment.get("metadata", {}) or {}
        annotations = judgment.get("annotations", []) or []
        full_text = judgment.get("full_text") or ""
        is_synthetic = bool(judgment.get("is_synthetic", False))

        if not dry_run and self.db is not None:
            self.db.upsert_judgment(
                {
                    "judgment_id": judgment_id,
                    "document_id": judgment.get("document_id", f"DOC-{judgment_id}"),
                    "metadata_id": judgment.get("metadata_id", f"META-{judgment_id}"),
                    "court_type": metadata.get("court_type"),
                    "case_register_number": metadata.get("case_register_number"),
                    "is_synthetic": is_synthetic,
                    "synthetic_banner": judgment.get("synthetic_banner"),
                    "source_hash": judgment.get("source_hash") or (stable_hash(full_text) if full_text else None),
                }
            )

        # Evaluate deterministic rules once
        rule_hits = self.rules.evaluate(judgment)
        rule_hits_by_dim: Dict[str, List[Any]] = {}
        for hit in rule_hits:
            rule_hits_by_dim.setdefault(hit.dimension, []).append(hit)

        # Group annotations by dimension
        ann_by_dim: Dict[str, List[Dict[str, Any]]] = {}
        for ann in annotations:
            dim = ann.get("dimension")
            if dim:
                ann_by_dim.setdefault(dim, []).append(ann)

        records: List[ClassificationRecord] = []
        explanations: List[ExplanationRecord] = []
        disagreements: List[Dict[str, Any]] = []

        for dim_enum in ClassificationDimension:
            dim = dim_enum.value
            candidates: List[Dict[str, Any]] = []

            # 1. Annotation-assisted candidates (Agent 004)
            for ann in ann_by_dim.get(dim, []):
                cid = ann.get("taxonomy_concept_id")
                concept = self.taxonomy.get_concept(cid) if cid else None
                if not concept and ann.get("label"):
                    match = self.taxonomy.resolve(ann["label"], dimension=dim)
                    if match:
                        cid = match.concept_id
                        concept = self.taxonomy.get_concept(cid)
                if concept:
                    score = 0.96 if ann.get("is_verified") else 0.78
                    candidates.append(
                        {
                            "taxonomy_concept_id": concept["concept_id"],
                            "label": concept["label"],
                            "method": ClassificationMethod.ANNOTATION_ASSISTED.value,
                            "score": score,
                            "explanation": f"Grounded in {'human-verified' if ann.get('is_verified') else 'unverified'} annotation {ann.get('annotation_id')}.",
                            "matched_terms": [],
                            "annotations": [ann],
                            "epistemic_qualifiers": self._extract_epistemic(dim, ann=ann, method=ClassificationMethod.ANNOTATION_ASSISTED.value, concept=concept),
                        }
                    )

            # 2. Rule-based candidates
            for hit in rule_hits_by_dim.get(dim, []):
                concept = self.taxonomy.get_concept(hit.target_concept_id)
                if concept:
                    candidates.append(
                        {
                            "taxonomy_concept_id": concept["concept_id"],
                            "label": concept["label"],
                            "method": ClassificationMethod.RULE_BASED.value,
                            "score": hit.confidence,
                            "explanation": f"Rule {hit.rule_id} (v{hit.rule_version}): {hit.explanation} Matched: {', '.join(hit.matched_terms)}.",
                            "matched_terms": hit.matched_terms,
                            "annotations": [],
                            "epistemic_qualifiers": self._extract_epistemic(dim, method=ClassificationMethod.RULE_BASED.value, concept=concept, text=full_text),
                        }
                    )

            # 3. Taxonomy-based matching on original source labels
            orig_label = self._original_label_for_dimension(dim, metadata)
            if orig_label:
                tax_match = self.taxonomy.resolve(orig_label, dimension=dim)
                if tax_match:
                    concept = self.taxonomy.get_concept(tax_match.concept_id) or {}
                    candidates.append(
                        {
                            "taxonomy_concept_id": tax_match.concept_id,
                            "label": tax_match.label,
                            "method": ClassificationMethod.TAXONOMY_BASED.value,
                            "score": tax_match.score,
                            "explanation": f"Taxonomy {tax_match.match_type} match on source label '{orig_label}'.",
                            "matched_terms": [orig_label],
                            "annotations": [],
                            "epistemic_qualifiers": self._extract_epistemic(dim, method=ClassificationMethod.TAXONOMY_BASED.value, concept=concept, text=full_text),
                        }
                    )

            # 4. Text-assisted BM25 candidate ranking
            if full_text:
                bm25_hits = self.bm25.score_text(full_text, dimension=dim, top_k=3)
                for bh in bm25_hits:
                    concept = self.taxonomy.get_concept(str(bh["taxonomy_concept_id"])) or {}
                    candidates.append(
                        {
                            "taxonomy_concept_id": str(bh["taxonomy_concept_id"]),
                            "label": str(bh["label"]),
                            "method": ClassificationMethod.TEXT_ASSISTED.value,
                            "score": float(bh["score"]),
                            "explanation": f"BM25 Indonesian legal text similarity (raw={bh['raw_bm25']}, score={bh['score']}).",
                            "matched_terms": [],
                            "annotations": [],
                            "epistemic_qualifiers": self._extract_epistemic(dim, method=ClassificationMethod.TEXT_ASSISTED.value, concept=concept, text=full_text),
                        }
                    )

            if not candidates:
                continue

            ranked = self.ranker.rank(candidates, multi_label=MULTI_LABEL_DIMENSIONS[dim])
            if ranked["disagreement"]:
                methods = list(ranked["method_tops"].items())
                if len(methods) >= 2:
                    disagreements.append(
                        {
                            "judgment_id": judgment_id,
                            "dimension": dim,
                            "method_a": methods[0][0],
                            "label_a": methods[0][1],
                            "method_b": methods[1][0],
                            "label_b": methods[1][1],
                        }
                    )

            for pri in ranked["primary"]:
                cid = pri["taxonomy_concept_id"]
                ev_items, has_passage = self.evidence_linker.link_evidence(
                    judgment=judgment,
                    dimension=dim,
                    concept_id=cid,
                    matched_terms=pri.get("matched_terms"),
                    annotation_hits=pri.get("annotations"),
                )

                # Substantive text dimensions require a supporting passage; otherwise mark NEEDS_SOURCE_REVIEW
                requires_passage = dim in {
                    ClassificationDimension.LEGAL_ISSUE.value,
                    ClassificationDimension.LEGAL_PRINCIPLE.value,
                    ClassificationDimension.EVIDENCE_TYPE.value,
                    ClassificationDimension.JUDICIAL_REASONING.value,
                }
                if requires_passage and not has_passage:
                    status = ReviewStatus.NEEDS_SOURCE_REVIEW.value
                else:
                    status = ReviewStatus.PENDING_HUMAN_REVIEW.value

                cls_id = stable_classification_id(judgment_id, dim, cid, classification_version)
                now = utc_now_iso()
                record = ClassificationRecord(
                    classification_id=cid and cls_id,
                    judgment_id=judgment_id,
                    metadata_id=judgment.get("metadata_id", f"META-{judgment_id}"),
                    classification_version=classification_version,
                    classification_dimension=dim,
                    taxonomy_concept_id=cid,
                    predicted_label=pri["label"],
                    original_source_label=orig_label,
                    classification_method=pri["method"],
                    confidence_score=round(float(pri["score"]), 4),
                    confidence_type=ConfidenceManager.confidence_type_for_method(pri["method"]),
                    supporting_evidence=ev_items,
                    source_references=[
                        f"{ev.document_id}#{'ann:' + ev.annotation_id if ev.annotation_id else f'chars:{ev.char_start}-{ev.char_end}' if ev.char_start is not None else 'metadata'}"
                        for ev in ev_items
                    ],
                    explanation=pri["explanation"],
                    alternative_candidates=ranked["alternatives"],
                    model_or_rule_version=f"engine-1.0.0/tax-{self.taxonomy.get_taxonomy_version(dim)}",
                    review_status=status,
                    review_decision=None,
                    reviewer_rationale="",
                    epistemic_qualifiers=pri.get("epistemic_qualifiers", {}),
                    is_synthetic=is_synthetic,
                    created_at=now,
                    updated_at=now,
                    provenance=[
                        {
                            "source_module": "05-case-classification",
                            "taxonomy_version": self.taxonomy.get_taxonomy_version(dim),
                            "taxonomy_stub": self.taxonomy.using_compatibility_stub,
                            "dry_run": dry_run,
                        }
                    ],
                )
                exp = self.explainer.build_explanation(
                    record=record,
                    supporting_metadata=metadata,
                    has_source_passage=has_passage,
                    using_taxonomy_stub=self.taxonomy.using_compatibility_stub,
                )
                records.append(record)
                explanations.append(exp)

                if not dry_run and self.db is not None:
                    self.db.save_classification_record(record)
                    with self.db.connect() as conn:
                        conn.execute(
                            """
                            INSERT OR REPLACE INTO classification_explanations (
                                explanation_id, classification_id, proposed_classification,
                                taxonomy_concept_id, method_used, reason, confidence_estimate,
                                known_limitations_json, review_status, explanation_json
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                exp.explanation_id,
                                exp.classification_id,
                                exp.proposed_classification,
                                exp.taxonomy_concept_id,
                                exp.method_used,
                                exp.reason,
                                exp.confidence_estimate,
                                json.dumps(exp.known_limitations, ensure_ascii=False),
                                exp.review_status,
                                json.dumps(exp.to_dict(), ensure_ascii=False),
                            ),
                        )
                        conn.commit()

        if not dry_run and self.db is not None and disagreements:
            with self.db.connect() as conn:
                for d in disagreements:
                    conn.execute(
                        """
                        INSERT INTO classification_disagreements (
                            judgment_id, classification_dimension, method_a, label_a, method_b, label_b, recorded_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            d["judgment_id"],
                            d["dimension"],
                            d["method_a"],
                            d["label_a"],
                            d["method_b"],
                            d["label_b"],
                            utc_now_iso(),
                        ),
                    )
                conn.commit()

        return {
            "judgment_id": judgment_id,
            "dry_run": dry_run,
            "classifications": records,
            "explanations": explanations,
            "disagreements": disagreements,
        }

    @staticmethod
    def _original_label_for_dimension(dim: str, metadata: Dict[str, Any]) -> str:
        if dim == ClassificationDimension.CASE_TYPE.value:
            return str(metadata.get("case_type_raw") or metadata.get("case_register_prefix") or "")
        if dim == ClassificationDimension.PROCEDURAL_STAGE.value:
            return str(metadata.get("procedural_stage_raw") or "")
        if dim == ClassificationDimension.LEGAL_DOMAIN.value:
            return str(metadata.get("legal_domain_raw") or "")
        return ""

    @staticmethod
    def _extract_epistemic(
        dim: str,
        ann: Optional[Dict[str, Any]] = None,
        method: str = "",
        concept: Optional[Dict[str, Any]] = None,
        text: str = "",
    ) -> Dict[str, str]:
        qualifiers: Dict[str, str] = {}
        if dim == ClassificationDimension.LEGAL_PRINCIPLE.value:
            if ann and ann.get("principle_origin"):
                qualifiers["principle_origin"] = str(ann["principle_origin"])
            elif method == ClassificationMethod.ANNOTATION_ASSISTED.value:
                qualifiers["principle_origin"] = PrincipleOrigin.ANNOTATOR_INTERPRETATION.value
            else:
                qualifiers["principle_origin"] = PrincipleOrigin.AI_CANDIDATE.value
        elif dim == ClassificationDimension.EVIDENCE_TYPE.value:
            if ann and ann.get("evidence_role"):
                qualifiers["evidence_role"] = str(ann["evidence_role"])
            else:
                lower = text.lower()
                if "ditolak" in lower or "dikesampingkan" in lower:
                    qualifiers["evidence_role"] = EvidenceRole.REJECTED_OR_LIMITED.value
                elif "dipertimbangkan" in lower or "dinilai" in lower:
                    qualifiers["evidence_role"] = EvidenceRole.ASSESSED.value
                elif "diajukan" in lower:
                    qualifiers["evidence_role"] = EvidenceRole.SUBMITTED.value
                else:
                    qualifiers["evidence_role"] = EvidenceRole.MENTIONED.value
        elif dim == ClassificationDimension.OUTCOME_REMEDY.value and concept:
            if concept.get("outcome_category"):
                qualifiers["outcome_category"] = str(concept["outcome_category"])
        return qualifiers
