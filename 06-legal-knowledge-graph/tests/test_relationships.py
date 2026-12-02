"""Tests for typed relationship creation, uniqueness, and AI governance."""

import pytest
from src.node_builder import build_node
from src.relationship_builder import build_relationship


def _sample_nodes():
    j = build_node(
        "Judgment",
        {
            "judgment_id": "SYN-J-1",
            "source_identifier": "SYN-J-1",
            "court_id": "SYN-C-1",
            "case_number": "1/SYN/2025",
            "decision_date": "2025-01-01",
            "source_document_id": "DOC-1",
            "source_hash": "a" * 64,
        },
    )
    c = build_node("Court", {"court_id": "SYN-C-1", "court_name": "Synthetic Court"})
    return j, c


def test_relationship_creation_and_uniqueness(empty_backend):
    j, c = _sample_nodes()
    empty_backend.upsert_node(j)
    empty_backend.upsert_node(c)
    rel = build_relationship(
        "DECIDED_BY", j, c, "DOC-1", "a" * 64, "HUMAN_VERIFIED", "manual", 1.0, "VERIFIED"
    )
    assert empty_backend.upsert_relationship(rel) is True
    assert empty_backend.upsert_relationship(rel) is False
    assert len(empty_backend.get_all_relationships()) == 1


def test_invalid_relationship_type_rejected():
    j, c = _sample_nodes()
    with pytest.raises(ValueError, match="Unsupported relationship_type"):
        build_relationship("RELATED_TO", j, c, "DOC-1", "a" * 64, "HUMAN_VERIFIED", "manual", 1.0, "VERIFIED")


def test_invalid_endpoint_type_rejected():
    j, c = _sample_nodes()
    with pytest.raises(ValueError, match="Invalid target node type"):
        build_relationship("CITES_PROVISION", j, c, "DOC-1", "a" * 64, "HUMAN_VERIFIED", "manual", 1.0, "VERIFIED")


def test_ai_suggested_cannot_be_verified():
    j, c = _sample_nodes()
    with pytest.raises(ValueError, match="AI_SUGGESTED"):
        build_relationship("DECIDED_BY", j, c, "DOC-1", "a" * 64, "AI_SUGGESTED", "llm", 0.9, "VERIFIED")


def test_ai_suggested_pending_review_allowed():
    j, c = _sample_nodes()
    rel = build_relationship(
        "DECIDED_BY", j, c, "DOC-1", "a" * 64, "AI_SUGGESTED", "rule_matcher", 0.75, "PENDING_HUMAN_REVIEW"
    )
    assert rel.verification_status.value == "PENDING_HUMAN_REVIEW"
