"""Tests for automated graph quality control validation."""

from src.graph_schema import DataClassification, GraphNode
from src.graph_validator import validate_graph
from src.node_builder import build_node


def test_mvp_passes_release_gate(mvp_backend):
    res = validate_graph(mvp_backend)
    assert res["blocking_errors_count"] == 0
    assert res["release_gate"] == "PASS"
    assert res["quality_score"] >= 90.0


def test_orphan_node_warning(empty_backend):
    empty_backend.upsert_node(build_node("Court", {"court_id": "ORPHAN-1", "court_name": "Orphan Court"}))
    res = validate_graph(empty_backend)
    assert any(f["rule_id"] == "ORPHAN_NODE" and f["severity"] == "WARNING" for f in res["findings"])


def test_missing_required_property_blocking(empty_backend):
    bad_node = GraphNode(node_id="BAD-1", node_type="Judgment", properties={"judgment_id": "BAD-1"})
    empty_backend.upsert_node(bad_node)
    res = validate_graph(empty_backend)
    assert res["blocking_errors_count"] > 0
    assert res["release_gate"] == "FAIL"


def test_allegation_cannot_be_ai_established(empty_backend):
    n = build_node(
        "FactualProposition",
        {
            "fact_id": "F-BAD",
            "judgment_id": "J1",
            "proposition_text": "AI claimed fact",
            "fact_category": "JUDICIALLY_ESTABLISHED",
            "assertion_origin": "AI_SUGGESTED",
            "verification_status": "PENDING_HUMAN_REVIEW",
        },
    )
    empty_backend.upsert_node(n)
    res = validate_graph(empty_backend)
    assert any(f["rule_id"] == "UNVERIFIED_JUDICIAL_FACT" for f in res["findings"])


def test_restricted_p4_node_blocked(empty_backend):
    n = build_node(
        "Court",
        {"court_id": "C-P4", "court_name": "Restricted"},
        data_classification=DataClassification.P4,
    )
    empty_backend.upsert_node(n)
    res = validate_graph(empty_backend)
    assert any(f["rule_id"] == "RESTRICTED_DATA_IN_GRAPH" for f in res["findings"])


def test_invalid_temporal_interval_blocked(empty_backend):
    p = build_node(
        "LegalProvision",
        {
            "provision_id": "P-BAD-TIME",
            "instrument_id": "I1",
            "article_number": "Art. 1",
            "legal_status": "ACTIVE",
            "verification_status": "VERIFIED",
            "effective_from": "2025-01-01",
            "effective_until": "2020-01-01",
        },
    )
    empty_backend.upsert_node(p)
    res = validate_graph(empty_backend)
    assert any(f["rule_id"] == "INVALID_TEMPORAL_INTERVAL" for f in res["findings"])
