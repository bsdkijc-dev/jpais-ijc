"""Tests 19-24: Graph Memory & Multi-Hop Traversal."""
from src.graph_retriever import GraphRetriever, VALID_RELATIONSHIP_TYPES


def test_19_graph_one_hop_traversal(memory_manager):
    gr = GraphRetriever(memory_manager)
    res = gr.multi_hop_traverse("NODE-J-001", max_hops=1)
    assert len(res["paths"]) >= 3
    assert "JPAIS-MEM-000002" in res["reached_memory_ids"]


def test_20_graph_multi_hop_traversal(memory_manager):
    gr = GraphRetriever(memory_manager)
    res = gr.multi_hop_traverse("NODE-J-001", max_hops=2)
    assert any(len(p["hops"]) == 2 for p in res["paths"])


def test_21_graph_traversal_provenance(memory_manager):
    gr = GraphRetriever(memory_manager)
    res = gr.multi_hop_traverse("NODE-J-001", max_hops=2)
    for p in res["paths"]:
        assert p["retrieval_method"] == "LOCAL_GRAPH_BFS"
        assert len(p["supporting_source_refs"]) >= 1
        for h in p["hops"]:
            assert h["relationship"] in VALID_RELATIONSHIP_TYPES


def test_22_graph_expand_from_memory_ids(memory_manager):
    gr = GraphRetriever(memory_manager)
    out = gr.expand_from_memory_ids(["JPAIS-MEM-000001"], max_hops=2)
    assert len(out["candidates"]) >= 2
    assert len(out["paths"]) >= 2


def test_23_graph_missing_start_node(memory_manager):
    gr = GraphRetriever(memory_manager)
    res = gr.multi_hop_traverse("NODE-DOES-NOT-EXIST")
    assert res["paths"] == []
    assert len(res["limitations"]) >= 1


def test_24_neo4j_adapter_status_honest():
    st = GraphRetriever.neo4j_adapter_status()
    assert "available" in st
    assert st["backend"] == "neo4j_bolt"
