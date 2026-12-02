"""Structured explanation generator for every proposed classification."""

from __future__ import annotations

from typing import Any, Dict, List

from src.models import ClassificationRecord, ExplanationRecord


class ExplanationEngine:
    """Builds transparent, non-overclaiming explanations for human reviewers."""

    def build_explanation(
        self,
        record: ClassificationRecord,
        supporting_metadata: Dict[str, Any],
        has_source_passage: bool,
        using_taxonomy_stub: bool = True,
    ) -> ExplanationRecord:
        limitations: List[str] = [
            "Automated classification is decision support only and not a judicial finding."
        ]
        if not has_source_passage:
            limitations.append(
                "No exact supporting passage was extracted; record requires source review (NEEDS_SOURCE_REVIEW)."
            )
        if using_taxonomy_stub:
            limitations.append(
                "Taxonomy concept resolved against Agent 005 compatibility stub; pending final taxonomy alignment."
            )
        if record.confidence_score is not None and record.confidence_score < 0.65:
            limitations.append("Low automated confidence estimate (< 0.65); human verification strongly advised.")

        passage_refs = []
        for ev in record.supporting_evidence:
            if ev.passage_text:
                offset_info = (
                    f"chars {ev.char_start}-{ev.char_end}"
                    if ev.char_start is not None
                    else "passage"
                )
                passage_refs.append(f"{ev.document_id} ({offset_info}): \"{ev.passage_text[:140]}...\"")
            elif ev.annotation_id:
                passage_refs.append(f"Annotation {ev.annotation_id} [{ev.verification_status}]")

        return ExplanationRecord(
            explanation_id=f"EXP-{record.classification_id}",
            classification_id=record.classification_id,
            proposed_classification=record.predicted_label,
            taxonomy_concept_id=record.taxonomy_concept_id,
            supporting_metadata={
                "court_type": supporting_metadata.get("court_type"),
                "case_register_number": supporting_metadata.get("case_register_number"),
                "procedural_stage_raw": supporting_metadata.get("procedural_stage_raw"),
            },
            supporting_passage_references=passage_refs,
            method_used=record.classification_method,
            reason=record.explanation,
            alternative_classifications=[a.to_dict() for a in record.alternative_candidates],
            confidence_estimate=record.confidence_score,
            known_limitations=limitations,
            review_status=record.review_status,
        )
