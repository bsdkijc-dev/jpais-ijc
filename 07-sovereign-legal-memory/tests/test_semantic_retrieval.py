"""Tests 14-18: Local Semantic Retrieval & Qdrant Adapter Status."""
from src.semantic_retriever import SemanticRetriever


def test_14_semantic_index_build(memory_manager):
    sem = SemanticRetriever(memory_manager)
    count = sem.build_index()
    assert count == 19  # 20 minus 1 REJECTED


def test_15_semantic_similarity_search(memory_manager):
    sem = SemanticRetriever(memory_manager)
    hits = sem.search("pencemaran limbah industri tanggung jawab mutlak", top_k=3)
    assert len(hits) >= 1
    assert hits[0]["memory_id"] == "JPAIS-MEM-000007"
    assert hits[0]["semantic_score"] > 0.0


def test_16_semantic_empty_or_oov_query(memory_manager):
    sem = SemanticRetriever(memory_manager)
    assert sem.search("xyzzyqwert12345") == []


def test_17_qdrant_adapter_status_honest():
    status = SemanticRetriever.qdrant_adapter_status()
    assert "available" in status
    assert status["fallback"] == "tfidf_numpy_local" if not status["available"] else True


def test_18_local_only_semantic_execution(memory_manager):
    sem = SemanticRetriever(memory_manager)
    assert sem.backend == "tfidf_numpy_local"
    hits = sem.search("pesangon PHK")
    assert len(hits) >= 1
