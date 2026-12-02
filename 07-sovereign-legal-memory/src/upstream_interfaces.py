"""
Compatibility interfaces for upstream JPAIS-IJC agents (001-007).
Documents missing upstream directories in the workspace and provides typed contracts
so 07-sovereign-legal-memory operates cleanly with synthetic data or live upstream mounts.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol


class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    VERIFIED_WITH_CORRECTIONS = "VERIFIED_WITH_CORRECTIONS"
    PENDING_HUMAN_REVIEW = "PENDING_HUMAN_REVIEW"
    AI_SUGGESTED = "AI_SUGGESTED"
    DISPUTED = "DISPUTED"
    REJECTED = "REJECTED"


class SourceStatus(str, Enum):
    APPROVED_PUBLIC = "APPROVED_PUBLIC"
    RESTRICTED_INTERNAL = "RESTRICTED_INTERNAL"
    SYNTHETIC_DEMO = "SYNTHETIC_DEMO"
    DEPRECATED = "DEPRECATED"


@dataclass(frozen=True)
class UpstreamModuleStatus:
    agent_id: str
    directory_name: str
    present_in_workspace: bool
    status_label: str
    notes: str


@dataclass
class CorpusDocumentRef:
    source_document_id: str
    source_hash: str
    source_status: SourceStatus
    is_synthetic: bool = False
    synthetic_label: Optional[str] = None


@dataclass
class JudgmentMetadataRef:
    source_judgment_id: str
    court_id: str
    case_type: str
    decision_date: Optional[str]
    legal_domain: str


@dataclass
class AnnotationRef:
    annotation_id: str
    memory_type: str
    source_passage_id: str
    verification_status: VerificationStatus


@dataclass
class TaxonomyConceptRef:
    concept_id: str
    preferred_label_id: str
    preferred_label_en: Optional[str]
    version: str
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None


@dataclass
class GraphNodeRef:
    node_id: str
    node_type: str
    label: str
    memory_id: Optional[str] = None


@dataclass
class GraphEdgeRef:
    edge_id: str
    source_node_id: str
    relationship_type: str
    target_node_id: str
    source_passage_id: Optional[str] = None
    verification_status: VerificationStatus = VerificationStatus.PENDING_HUMAN_REVIEW


class GovernancePolicyInterface(Protocol):
    def is_source_allowed_for_retrieval(self, source_status: str, allow_synthetic: bool) -> bool: ...


class KnowledgeGraphInterface(Protocol):
    def get_neighbors(self, node_id: str, max_hops: int = 2) -> List[Dict[str, Any]]: ...


UPSTREAM_MODULES = [
    ("Agent 001 — Governance", "00-governance-and-standards"),
    ("Agent 002 — Judgment Corpus", "01-public-judgment-corpus"),
    ("Agent 003 — Metadata", "02-judgment-metadata"),
    ("Agent 004 — Annotation", "03-legal-annotation"),
    ("Agent 005 — Legal Taxonomy", "04-legal-taxonomy"),
    ("Agent 006 — Case Classification", "05-case-classification"),
    ("Agent 007 — Legal Knowledge Graph", "06-legal-knowledge-graph"),
]


def audit_upstream_modules(repo_root: Optional[Path] = None) -> List[UpstreamModuleStatus]:
    """Inspects jpais-ijc/ root for upstream modules without fabricating missing datasets."""
    if repo_root is None:
        repo_root = Path(__file__).resolve().parent.parent.parent
    results: List[UpstreamModuleStatus] = []
    for agent_id, dirname in UPSTREAM_MODULES:
        target = repo_root / dirname
        exists = target.exists() and target.is_dir()
        results.append(
            UpstreamModuleStatus(
                agent_id=agent_id,
                directory_name=dirname,
                present_in_workspace=exists,
                status_label="AVAILABLE" if exists else "GAP_DOCUMENTED",
                notes=(
                    "Upstream directory mounted."
                    if exists
                    else "Not found in workspace; compatibility interface active."
                ),
            )
        )
    return results


class DefaultGovernancePolicy:
    """Compatibility implementation of Agent 001 access & synthetic-separation rules."""

    def is_source_allowed_for_retrieval(self, source_status: str, allow_synthetic: bool = True) -> bool:
        if source_status == SourceStatus.DEPRECATED.value:
            return False
        if source_status == SourceStatus.SYNTHETIC_DEMO.value and not allow_synthetic:
            return False
        if source_status == SourceStatus.RESTRICTED_INTERNAL.value:
            return False
        return source_status in {SourceStatus.APPROVED_PUBLIC.value, SourceStatus.SYNTHETIC_DEMO.value}
