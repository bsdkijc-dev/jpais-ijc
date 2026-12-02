"""Source-grounded evidence linking without fabricating page numbers or passages."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from src.models import EvidenceItem, stable_hash


class EvidenceLinker:
    """Links classification candidates to verifiable passages, annotations, or metadata."""

    def link_evidence(
        self,
        judgment: Dict[str, Any],
        dimension: str,
        concept_id: str,
        matched_terms: List[str] | None = None,
        annotation_hits: List[Dict[str, Any]] | None = None,
    ) -> Tuple[List[EvidenceItem], bool]:
        """Return (evidence_items, has_source_passage). Never fabricates page/paragraph numbers."""
        judgment_id = judgment["judgment_id"]
        document_id = judgment.get("document_id", f"DOC-{judgment_id}")
        metadata_id = judgment.get("metadata_id", f"META-{judgment_id}")
        full_text = judgment.get("full_text") or ""
        source_hash = judgment.get("source_hash") or (stable_hash(full_text) if full_text else None)

        items: List[EvidenceItem] = []
        has_passage = False

        # 1. Verified annotations from Agent 004 (highest evidence priority)
        for idx, ann in enumerate(annotation_hits or []):
            passage = ann.get("passage_text")
            if passage:
                has_passage = True
            items.append(
                EvidenceItem(
                    evidence_id=f"EVD-{judgment_id}-{dimension}-ANN-{idx+1}",
                    judgment_id=judgment_id,
                    document_id=document_id,
                    page_number=ann.get("page_number"),
                    section=ann.get("section"),
                    paragraph_offset=ann.get("paragraph_offset"),
                    char_start=ann.get("char_start"),
                    char_end=ann.get("char_end"),
                    passage_text=passage,
                    source_hash=source_hash,
                    annotation_id=ann.get("annotation_id"),
                    metadata_id=metadata_id,
                    taxonomy_concept_id=concept_id,
                    extraction_method="ANNOTATION_ASSISTED",
                    verification_status="ANNOTATION_VERIFIED" if ann.get("is_verified") else "UNVERIFIED",
                    evidence_role=ann.get("evidence_role"),
                )
            )

        # 2. Passage search in full_text for matched terms
        if full_text and matched_terms:
            lower_text = full_text.lower()
            for idx, term in enumerate(matched_terms):
                clean_term = term.split(":", 1)[-1].lower() if ":" in term else term.lower()
                pos = lower_text.find(clean_term)
                if pos != -1:
                    start = max(0, pos - 60)
                    end = min(len(full_text), pos + len(clean_term) + 120)
                    snippet = full_text[start:end].strip()
                    has_passage = True
                    items.append(
                        EvidenceItem(
                            evidence_id=f"EVD-{judgment_id}-{dimension}-TXT-{idx+1}",
                            judgment_id=judgment_id,
                            document_id=document_id,
                            page_number=None,  # Never fabricate page numbers
                            section=None,
                            paragraph_offset=None,
                            char_start=start,
                            char_end=end,
                            passage_text=snippet,
                            source_hash=source_hash,
                            annotation_id=None,
                            metadata_id=metadata_id,
                            taxonomy_concept_id=concept_id,
                            extraction_method="EXACT_OFFSET_EXTRACTION",
                            verification_status="UNVERIFIED",
                            evidence_role=None,
                        )
                    )
                    break

        # 3. Metadata-only fallback when no passage is available
        if not items:
            items.append(
                EvidenceItem(
                    evidence_id=f"EVD-{judgment_id}-{dimension}-META-1",
                    judgment_id=judgment_id,
                    document_id=document_id,
                    page_number=None,
                    section=None,
                    paragraph_offset=None,
                    char_start=None,
                    char_end=None,
                    passage_text=None,
                    source_hash=source_hash,
                    annotation_id=None,
                    metadata_id=metadata_id,
                    taxonomy_concept_id=concept_id,
                    extraction_method="METADATA_REFERENCE",
                    verification_status="NEEDS_SOURCE_REVIEW",
                    evidence_role=None,
                )
            )

        return items, has_passage
