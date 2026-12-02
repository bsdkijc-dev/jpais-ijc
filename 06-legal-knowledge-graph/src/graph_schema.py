"""Controlled graph schema definitions, enums, and Pydantic models for JPAIS-IJC."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional

import pydantic
from pydantic import BaseModel, Field

_PYDANTIC_V2 = int(pydantic.__version__.split(".")[0]) >= 2
if _PYDANTIC_V2:
    from pydantic import ValidationInfo, field_validator
else:
    from pydantic import validator


class DataClassification(str, Enum):
    S0 = "S0"  # Synthetic
    P0 = "P0"  # Public Approved
    P1 = "P1"  # Public Source, Review Required
    P2 = "P2"  # Internal
    P3 = "P3"  # Confidential
    P4 = "P4"  # Highly Restricted


class AssertionOrigin(str, Enum):
    HUMAN_CREATED = "HUMAN_CREATED"
    HUMAN_VERIFIED = "HUMAN_VERIFIED"
    RULE_BASED_EXTRACTED = "RULE_BASED_EXTRACTED"
    AI_SUGGESTED = "AI_SUGGESTED"
    HUMAN_CORRECTED = "HUMAN_CORRECTED"
    IMPORTED_FROM_VERIFIED_ANNOTATION = "IMPORTED_FROM_VERIFIED_ANNOTATION"


class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PENDING_HUMAN_REVIEW = "PENDING_HUMAN_REVIEW"
    UNVERIFIED = "UNVERIFIED"
    DISPUTED = "DISPUTED"
    REJECTED = "REJECTED"


class FactCategory(str, Enum):
    ALLEGED = "ALLEGED"
    ADMITTED = "ADMITTED"
    DISPUTED = "DISPUTED"
    EVIDENTIARY = "EVIDENTIARY"
    JUDICIALLY_ESTABLISHED = "JUDICIALLY_ESTABLISHED"
    ANNOTATOR_INTERPRETATION = "ANNOTATOR_INTERPRETATION"
    AI_SUGGESTED = "AI_SUGGESTED"


class EvidentiaryStatus(str, Enum):
    MENTIONED = "MENTIONED"
    SUBMITTED = "SUBMITTED"
    ADMITTED = "ADMITTED"
    CHALLENGED = "CHALLENGED"
    ASSESSED = "ASSESSED"
    REJECTED = "REJECTED"


class ReasoningOrigin(str, Enum):
    COURT_REASONING = "COURT_REASONING"
    PARTY_SUBMISSION = "PARTY_SUBMISSION"
    ANNOTATOR_INTERPRETATION = "ANNOTATOR_INTERPRETATION"
    AI_SUGGESTED = "AI_SUGGESTED"


NODE_ID_FIELDS: Dict[str, str] = {
    "Judgment": "judgment_id",
    "Court": "court_id",
    "CourtLevel": "court_level_id",
    "Jurisdiction": "jurisdiction_id",
    "LegalDomain": "domain_id",
    "CaseType": "case_type_id",
    "LegalIssue": "issue_id",
    "LegalConcept": "concept_id",
    "LegalPrinciple": "principle_id",
    "LegalDoctrine": "doctrine_id",
    "LegalProvision": "provision_id",
    "LegalInstrument": "instrument_id",
    "PartyRole": "party_role_id",
    "FactualProposition": "fact_id",
    "EvidenceItem": "evidence_id",
    "Annotation": "annotation_id",
    "SourcePassage": "passage_id",
    "JudicialReasoning": "reasoning_id",
    "JudicialFinding": "finding_id",
    "LegalArgument": "argument_id",
    "ProceduralStage": "stage_id",
    "JudicialOutcome": "outcome_id",
    "Remedy": "remedy_id",
    "JudgeReference": "judge_ref_id",
    "LegalSource": "legal_source_id",
    "TaxonomyConcept": "taxonomy_concept_id",
    "Classification": "classification_id",
}

ALLOWED_RELATIONSHIP_TYPES: Dict[str, Dict[str, List[str]]] = {
    "DECIDED_BY": {"from": ["Judgment"], "to": ["Court"]},
    "HAS_CASE_TYPE": {"from": ["Judgment"], "to": ["CaseType"]},
    "BELONGS_TO_DOMAIN": {"from": ["Judgment"], "to": ["LegalDomain"]},
    "HAS_PROCEDURAL_STAGE": {"from": ["Judgment"], "to": ["ProceduralStage"]},
    "HAS_OUTCOME": {"from": ["Judgment"], "to": ["JudicialOutcome"]},
    "PROVIDES_REMEDY": {"from": ["Judgment"], "to": ["Remedy"]},
    "ADDRESSES_ISSUE": {"from": ["Judgment", "JudicialReasoning"], "to": ["LegalIssue"]},
    "CONSIDERS_CONCEPT": {"from": ["Judgment"], "to": ["LegalConcept"]},
    "CITES_PROVISION": {"from": ["Judgment"], "to": ["LegalProvision"]},
    "CONTAINS_REASONING": {"from": ["Judgment"], "to": ["JudicialReasoning"]},
    "INTERPRETS": {"from": ["JudicialReasoning"], "to": ["LegalProvision"]},
    "APPLIES": {"from": ["JudicialReasoning"], "to": ["LegalPrinciple", "LegalDoctrine"]},
    "REACHES_FINDING": {"from": ["Judgment"], "to": ["JudicialFinding"]},
    "DISCUSSES_EVIDENCE": {"from": ["Judgment"], "to": ["EvidenceItem"]},
    "SUPPORTS_PROPOSITION": {"from": ["EvidenceItem"], "to": ["FactualProposition"]},
    "CHALLENGES_PROPOSITION": {"from": ["EvidenceItem"], "to": ["FactualProposition"]},
    "CONCERNS_PROPOSITION": {"from": ["JudicialFinding"], "to": ["FactualProposition"]},
    "SUPPORTS_ANNOTATION": {"from": ["SourcePassage"], "to": ["Annotation"]},
    "HAS_SOURCE": {"from": ["Judgment"], "to": ["LegalSource"]},
    "GROUNDED_IN": {
        "from": ["Annotation", "JudicialReasoning", "JudicialFinding", "FactualProposition", "EvidenceItem"],
        "to": ["SourcePassage"],
    },
    "PUBLISHED_IN": {"from": ["LegalProvision"], "to": ["LegalInstrument"]},
    "USES_CONCEPT": {"from": ["Classification", "LegalIssue"], "to": ["TaxonomyConcept"]},
    "HAS_CLASSIFICATION": {"from": ["Judgment"], "to": ["Classification"]},
    "CITES_JUDGMENT": {"from": ["Judgment"], "to": ["Judgment"]},
    "REFERS_TO_JUDGMENT": {"from": ["Judgment"], "to": ["Judgment"]},
    "REVIEWS_DECISION": {"from": ["Judgment"], "to": ["Judgment"]},
    "OVERRULES_OR_DISTINGUISHES": {"from": ["Judgment"], "to": ["Judgment"]},
    "AMENDS": {"from": ["LegalInstrument"], "to": ["LegalInstrument"]},
    "REPEALS": {"from": ["LegalInstrument"], "to": ["LegalInstrument"]},
    "REPLACES": {"from": ["LegalProvision"], "to": ["LegalProvision"]},
    "SUPERSEDES": {"from": ["LegalProvision"], "to": ["LegalProvision"]},
}

REQUIRED_NODE_PROPERTIES: Dict[str, List[str]] = {
    "Judgment": ["judgment_id", "source_identifier", "court_id", "case_number", "decision_date", "source_document_id", "source_hash", "data_classification"],
    "Court": ["court_id", "court_name"],
    "LegalDomain": ["domain_id", "label"],
    "LegalIssue": ["issue_id", "preferred_label", "verification_status"],
    "LegalConcept": ["concept_id", "preferred_label"],
    "LegalPrinciple": ["principle_id", "preferred_label"],
    "LegalProvision": ["provision_id", "instrument_id", "article_number", "legal_status", "verification_status"],
    "LegalInstrument": ["instrument_id", "official_title", "instrument_number", "instrument_year"],
    "FactualProposition": ["fact_id", "judgment_id", "proposition_text", "fact_category", "assertion_origin", "verification_status"],
    "EvidenceItem": ["evidence_id", "evidence_type", "judgment_id", "evidentiary_status", "verification_status"],
    "SourcePassage": ["passage_id", "document_id", "judgment_id", "text_hash", "source_integrity_status"],
    "JudicialReasoning": ["reasoning_id", "reasoning_type", "reasoning_text", "reasoning_origin", "verification_status"],
    "JudicialFinding": ["finding_id", "judgment_id", "finding_text", "verification_status"],
    "Annotation": ["annotation_id", "judgment_id", "verification_status"],
    "TaxonomyConcept": ["taxonomy_concept_id", "preferred_label"],
    "Classification": ["classification_id", "judgment_id", "verification_status"],
    "LegalSource": ["legal_source_id", "source_title", "source_hash"],
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class GraphNode(BaseModel):
    node_id: str
    node_type: str
    data_classification: DataClassification = DataClassification.S0
    properties: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=utc_now_iso)
    updated_at: str = Field(default_factory=utc_now_iso)

    if _PYDANTIC_V2:
        @field_validator("node_type")
        @classmethod
        def validate_node_type(cls, v: str) -> str:
            if v not in NODE_ID_FIELDS:
                raise ValueError(f"Unsupported node_type: {v}")
            return v
    else:
        @validator("node_type")
        def validate_node_type(cls, v: str) -> str:
            if v not in NODE_ID_FIELDS:
                raise ValueError(f"Unsupported node_type: {v}")
            return v


class GraphRelationship(BaseModel):
    relationship_id: str
    relationship_type: str
    source_node_id: str
    target_node_id: str
    source_passage_id: Optional[str] = None
    source_document_id: str
    source_hash: str
    assertion_origin: AssertionOrigin
    extraction_method: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    verification_status: VerificationStatus
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    reviewer_reference: Optional[str] = None
    properties: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=utc_now_iso)

    if _PYDANTIC_V2:
        @field_validator("relationship_type")
        @classmethod
        def validate_rel_type(cls, v: str) -> str:
            if v not in ALLOWED_RELATIONSHIP_TYPES:
                raise ValueError(f"Unsupported relationship_type: {v}")
            return v

        @field_validator("verification_status")
        @classmethod
        def enforce_ai_governance(cls, v: VerificationStatus, info: ValidationInfo) -> VerificationStatus:
            origin = info.data.get("assertion_origin")
            if origin == AssertionOrigin.AI_SUGGESTED and v == VerificationStatus.VERIFIED:
                raise ValueError("AI_SUGGESTED relationships cannot be marked VERIFIED without human review.")
            return v
    else:
        @validator("relationship_type")
        def validate_rel_type(cls, v: str) -> str:
            if v not in ALLOWED_RELATIONSHIP_TYPES:
                raise ValueError(f"Unsupported relationship_type: {v}")
            return v

        @validator("verification_status")
        def enforce_ai_governance(cls, v: VerificationStatus, values: Dict[str, Any]) -> VerificationStatus:
            origin = values.get("assertion_origin")
            if origin == AssertionOrigin.AI_SUGGESTED and v == VerificationStatus.VERIFIED:
                raise ValueError("AI_SUGGESTED relationships cannot be marked VERIFIED without human review.")
            return v
