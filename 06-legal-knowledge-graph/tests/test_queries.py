"""Tests for core graph research queries, analytics, and Cypher query library syntax."""

from pathlib import Path

from src.graph_analytics import compute_graph_analytics
from src.graph_schema import VerificationStatus

ROOT_DIR = Path(__file__).resolve().parent.parent


def test_cypher_research_library_has_15_queries():
    cypher_text = (ROOT_DIR / "cypher" / "research-queries" / "research_queries.cypher").read_text(encoding="utf-8")
    for idx in range(1, 16):
        assert f"// Q{idx}." in cypher_text


def test_query_judgments_by_issue(mvp_backend):
    iss_rels = [r for r in mvp_backend.get_all_relationships("ADDRESSES_ISSUE") if r.target_node_id == "SYN-ISS-01"]
    assert len(iss_rels) >= 2


def test_query_provisions_cited_by_judgment(mvp_backend):
    prov_rels = [r for r in mvp_backend.get_all_relationships("CITES_PROVISION") if r.source_node_id == "SYN-JUD-001"]
    assert len(prov_rels) >= 2


def test_query_citation_network(mvp_backend):
    cites = mvp_backend.get_all_relationships("CITES_JUDGMENT")
    reviews = mvp_backend.get_all_relationships("REVIEWS_DECISION")
    assert len(cites) >= 1
    assert len(reviews) >= 1


def test_query_unverified_relationships(mvp_backend):
    unverified = [
        r
        for r in mvp_backend.get_all_relationships()
        if r.verification_status in {VerificationStatus.UNVERIFIED, VerificationStatus.PENDING_HUMAN_REVIEW}
    ]
    assert len(unverified) >= 1


def test_query_evidence_statuses_and_analytics(mvp_backend):
    evid_nodes = mvp_backend.get_all_nodes("EvidenceItem")
    statuses = {e.properties["evidentiary_status"] for e in evid_nodes}
    assert "ADMITTED" in statuses
    assert "CHALLENGED" in statuses
    analytics = compute_graph_analytics(mvp_backend)
    assert analytics["connected_components_count"] >= 1
    assert "centrality does not imply legal authority" in analytics["disclaimer"]
