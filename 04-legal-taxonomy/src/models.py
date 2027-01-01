"""Pydantic data models for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


VALID_STATUSES = {
    "DRAFT",
    "PROPOSED",
    "UNDER_REVIEW",
    "APPROVED",
    "ACTIVE",
    "SUPERSEDED",
    "DEPRECATED",
    "WITHDRAWN",
}

VALID_REVIEW_STATUSES = {
    "PENDING_HUMAN_REVIEW",
    "NEEDS_LEGAL_REVIEW",
    "APPROVED_BY_HUMAN",
    "REJECTED",
    "UNCLASSIFIED",
    "UNMAPPED",
}

VALID_CONCEPT_TYPES = {
    "LEGAL_DOMAIN",
    "CASE_TYPE",
    "LEGAL_ISSUE",
    "LEGAL_PRINCIPLE",
    "LEGISLATION_INSTRUMENT",
    "LEGAL_PROVISION",
    "PROCEDURAL_STAGE",
    "EVIDENCE_TYPE",
    "JUDICIAL_REASONING",
    "REMEDY_OUTCOME",
    "COURT_JURISDICTION",
    "SYNTHETIC_EXAMPLE",
}

VALID_LANGUAGES = {"id", "en"}

VALID_MAPPING_TYPES = {
    "EXACT_MATCH",
    "CLOSE_MATCH",
    "BROADER_MATCH",
    "NARROWER_MATCH",
    "RELATED_ONLY",
    "NO_MATCH",
    "AMBIGUOUS",
}


class ProvenanceRecord(BaseModel):
    source_id: str
    verification_status: str = "UNVERIFIED"
    recorded_by: str = "JPAIS-IJC-MicroAgent-005"
    recorded_at: str = ""


class ConceptSchemeModel(BaseModel):
    scheme_id: str
    dimension_code: str
    preferred_label: str
    english_label: str
    description: str
    language: str = "id"
    status: str = "PROPOSED"
    taxonomy_version: str = "1.0.0"


class ConceptModel(BaseModel):
    concept_id: str
    scheme_id: str
    preferred_label_id: str = "id"
    preferred_label: str
    english_label: Optional[str] = None
    alternative_labels: List[str] = Field(default_factory=list)
    definition: str = ""
    scope_note: str = ""
    domain: str = ""
    concept_type: str
    broader_concept_ids: List[str] = Field(default_factory=list)
    narrower_concept_ids: List[str] = Field(default_factory=list)
    related_concept_ids: List[str] = Field(default_factory=list)
    source_references: List[str] = Field(default_factory=list)
    legal_provision_references: List[str] = Field(default_factory=list)
    language: str = "id"
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    taxonomy_version: str = "1.1.0"
    status: str = "PROPOSED"
    confidence: Optional[float] = None
    review_status: str = "PENDING_HUMAN_REVIEW"
    is_synthetic: bool = False
    synthetic_notice: Optional[str] = None
    created_at: str = ""
    updated_at: str = ""
    provenance: List[ProvenanceRecord] = Field(default_factory=list)


class RelationshipModel(BaseModel):
    relationship_id: str
    source_concept_id: str
    target_concept_id: str
    relationship_type: str
    rationale: str = ""
    status: str = "PROPOSED"


class LegalSourceModel(BaseModel):
    source_id: str
    source_title: str
    issuing_institution: str
    document_identifier: str
    publication_date: Optional[str] = None
    relevant_article_or_page: Optional[str] = None
    source_url_or_path: Optional[str] = None
    retrieval_date: Optional[str] = None
    integrity_hash: Optional[str] = None
    verification_status: str = "UNVERIFIED"
    reviewer_decision: str = "PENDING_HUMAN_REVIEW"
    legal_status: str = "NOT_CHECKED"
    replaced_by: Optional[str] = None
    short_title: Optional[str] = None


class LegacyMappingModel(BaseModel):
    legacy_record_id: str
    legacy_label: str
    legacy_source: str
    proposed_concept_id: Optional[str] = None
    mapping_type: str
    mapping_rationale: str = ""
    mapping_confidence: float = 0.0
    source_reference: Optional[str] = None
    review_status: str = "PENDING_HUMAN_REVIEW"
    reviewer: Optional[str] = None
    review_date: Optional[str] = None


class ValidationIssue(BaseModel):
    severity: str  # "ERROR" or "WARNING"
    validator: str
    code: str
    concept_id: Optional[str] = None
    message: str
