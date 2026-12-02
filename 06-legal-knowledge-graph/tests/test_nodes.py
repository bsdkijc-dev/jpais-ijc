"""Tests for node creation, stable IDs, uniqueness, and privacy safeguards."""

import pytest
from src.graph_schema import DataClassification
from src.metadata_connector import metadata_record_to_judgment_node
from src.node_builder import build_node


def test_node_creation_and_stable_id():
    node = build_node(
        "Court",
        {"court_id": "SYN-C-1", "court_name": "Synthetic Court"},
        DataClassification.S0,
    )
    assert node.node_id == "SYN-C-1"
    assert node.properties["synthetic_label"] == "SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD"


def test_node_uniqueness_upsert(empty_backend):
    n1 = build_node("Court", {"court_id": "SYN-C-1", "court_name": "Court V1"})
    n2 = build_node("Court", {"court_id": "SYN-C-1", "court_name": "Court V2"})
    assert empty_backend.upsert_node(n1) is True
    assert empty_backend.upsert_node(n2) is False
    assert len(empty_backend.get_all_nodes("Court")) == 1
    assert empty_backend.get_node("SYN-C-1").properties["court_name"] == "Court V2"


def test_missing_stable_id_rejected_by_default():
    with pytest.raises(ValueError, match="Missing required stable identifier"):
        build_node("Court", {"court_name": "No ID Court"})


def test_controlled_local_id_generation():
    node = build_node("LegalConcept", {"preferred_label": "Synthetic Concept"}, allow_local_id=True)
    assert node.node_id.startswith("LOCAL-LEGALC-")
    assert node.properties["id_provenance"] == "CONTROLLED_LOCAL_ID"


def test_sensitive_pii_rejected():
    with pytest.raises(ValueError, match="prohibited"):
        build_node("PartyRole", {"party_role_id": "PR-1", "role_label": "Claimant", "nik": "1234567890123456"})


def test_metadata_connector_integration():
    node = metadata_record_to_judgment_node(
        {
            "judgment_id": "SYN-J-99",
            "court_id": "SYN-C-1",
            "case_number": "99/SYN/2025",
            "decision_date": "2025-01-10",
            "source_document_id": "DOC-99",
            "source_hash": "abcd1234abcd1234",
            "data_classification": "S0",
        }
    )
    assert node.node_type == "Judgment"
    assert node.node_id == "SYN-J-99"
