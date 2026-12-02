"""Core data models, enums, and stable identifier helpers for 05-case-classification."""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional


class ClassificationDimension(str, Enum):
    LEGAL_DOMAIN = "legal_domain"
    CASE_TYPE = "case_type"
    LEGAL_ISSUE = "legal_issue"
    LEGAL_PRINCIPLE = "legal_principle"
    PROCEDURAL_STAGE = "procedural_stage"
    EVIDENCE_TYPE = "evidence_type"
    JUDICIAL_REASONING = "judicial_reasoning"
    OUTCOME_REMEDY = "outcome_remedy"


class ReviewStatus(str, Enum):
    UNCLASSIFIED = "UNCLASSIFIED"
    CANDIDATE_GENERATED = "CANDIDATE_GENERATED"
    PENDING_HUMAN_REVIEW = "PENDING_HUMAN_REVIEW"
    VERIFIED = "VERIFIED"
    VERIFIED_WITH_CORRECTIONS = "VERIFIED_WITH_CORRECTIONS"
    DISPUTED = "DISPUTED"
    REJECTED = "REJECTED"
    INCOMPLETE = "INCOMPLETE"
    NEEDS_SOURCE_REVIEW = "NEEDS_SOURCE_REVIEW"
    NEEDS_TAXONOMY_REVIEW = "NEEDS_TAXONOMY_REVIEW"
    SUPERSEDED = "SUPERSEDED"
    WITHDRAWN = "WITHDRAWN"


class ConfidenceType(str, Enum):
    MODEL_ESTIMATE = "MODEL_ESTIMATE"
    RULE_CONFIDENCE = "RULE_CONFIDENCE"
    ANNOTATION_WEIGHT = "ANNOTATION_WEIGHT"
    HUMAN_VERIFIED = "HUMAN_VERIFIED"


class ClassificationMethod(str, Enum):
    RULE_BASED = "RULE_BASED"
    TAXONOMY_BASED = "TAXONOMY_BASED"
    ANNOTATION_ASSISTED = "ANNOTATION_ASSISTED"
    TEXT_ASSISTED = "TEXT_ASSISTED"
    MACHINE_LEARNING = "MACHINE_LEARNING"
    HYBRID_FUSION = "HYBRID_FUSION"


class PrincipleOrigin(str, Enum):
    EXPLICITLY_CITED = "EXPLICITLY_CITED"
    REASONING_DERIVED = "REASONING_DERIVED"
    ANNOTATOR_INTERPRETATION = "ANNOTATOR_INTERPRETATION"
    AI_CANDIDATE = "AI_CANDIDATE"


class EvidenceRole(str, Enum):
    MENTIONED = "MENTIONED"
    SUBMITTED = "SUBMITTED"
    ADMITTED = "ADMITTED"
    CHALLENGED = "CHALLENGED"
    ASSESSED = "ASSESSED"
    REJECTED_OR_LIMITED = "REJECTED_OR_LIMITED"


class OutcomeCategory(str, Enum):
    PROCEDURAL_DISPOSITION = "PROCEDURAL_DISPOSITION"
    SUBSTANTIVE_DECISION = "SUBSTANTIVE_DECISION"
    JUDICIAL_REMEDY = "JUDICIAL_REMEDY"
    ENFORCEMENT_STATUS = "ENFORCEMENT_STATUS"


class ReviewDecisionAction(str, Enum):
    ACCEPT = "ACCEPT"
    CORRECT = "CORRECT"
    REJECT = "REJECT"
    DISPUTE = "DISPUTE"
    REQUEST_SOURCE_REVIEW = "REQUEST_SOURCE_REVIEW"
    REQUEST_TAXONOMY_REVIEW = "REQUEST_TAXONOMY_REVIEW"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def stable_classification_id(
    judgment_id: str,
    dimension: str,
    concept_id: str,
    version: str = "1.0.0",
) -> str:
    """Generate a deterministic JPAIS-CLS-XXXXXX identifier."""
    raw = f"{judgment_id}|{dimension}|{concept_id}|{version}".encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    num = int(digest[:8], 16) % 900000 + 100000
    return f"JPAIS-CLS-{num:06d}"


def stable_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class EvidenceItem:
    evidence_id: str
    judgment_id: str
    extraction_method: str
    verification_status: str = "UNVERIFIED"
    document_id: Optional[str] = None
    page_number: Optional[int] = None
    section: Optional[str] = None
    paragraph_offset: Optional[int] = None
    char_start: Optional[int] = None
    char_end: Optional[int] = None
    passage_text: Optional[str] = None
    source_hash: Optional[str] = None
    annotation_id: Optional[str] = None
    metadata_id: Optional[str] = None
    taxonomy_concept_id: Optional[str] = None
    evidence_role: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AlternativeCandidate:
    taxonomy_concept_id: str
    label: str
    score: float
    method: str = "HYBRID_FUSION"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ExplanationRecord:
    explanation_id: str
    classification_id: str
    proposed_classification: str
    taxonomy_concept_id: str
    method_used: str
    reason: str
    confidence_estimate: Optional[float]
    known_limitations: List[str]
    review_status: str
    supporting_metadata: Dict[str, Any] = field(default_factory=dict)
    supporting_passage_references: List[str] = field(default_factory=list)
    alternative_classifications: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def format_human_readable(self) -> str:
        alts = ", ".join(
            f"{a.get('label')} ({a.get('score', 0):.2f})"
            for a in self.alternative_classifications
        ) or "None"
        ev = "; ".join(self.supporting_passage_references) or "No passage reference (NEEDS_SOURCE_REVIEW)"
        return (
            f"Proposed classification:\n{self.proposed_classification} [{self.taxonomy_concept_id}]\n\n"
            f"Evidence:\n{ev}\n\n"
            f"Method:\n{self.method_used}\n\n"
            f"Reason:\n{self.reason}\n\n"
            f"Alternative candidates:\n{alts}\n\n"
            f"Status:\n{self.review_status}"
        )


@dataclass
class ClassificationRecord:
    classification_id: str
    judgment_id: str
    metadata_id: str
    classification_version: str
    classification_dimension: str
    taxonomy_concept_id: str
    predicted_label: str
    original_source_label: str
    classification_method: str
    confidence_score: Optional[float]
    confidence_type: str
    supporting_evidence: List[EvidenceItem]
    source_references: List[str]
    explanation: str
    alternative_candidates: List[AlternativeCandidate]
    model_or_rule_version: str
    review_status: str = ReviewStatus.PENDING_HUMAN_REVIEW.value
    review_decision: Optional[str] = None
    reviewer_rationale: str = ""
    epistemic_qualifiers: Dict[str, str] = field(default_factory=dict)
    is_synthetic: bool = False
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)
    provenance: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["supporting_evidence"] = [e.to_dict() for e in self.supporting_evidence]
        data["alternative_candidates"] = [a.to_dict() for a in self.alternative_candidates]
        return data
