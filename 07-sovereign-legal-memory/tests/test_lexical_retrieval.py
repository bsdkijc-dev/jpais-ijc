"""Tests 7-13: Lexical FTS5 & Metadata Retrieval."""
from src.lexical_retriever import LexicalRetriever


def test_07_lexical_fts5_search(memory_manager):
    lex = LexicalRetriever(memory_manager)
    hits = lex.search("wanprestasi pengadaan")
    assert len(hits) >= 1
    assert any(h["memory_id"] == "JPAIS-MEM-000001" for h in hits)


def test_08_lexical_exact_phrase(memory_manager):
    lex = LexicalRetriever(memory_manager)
    hits = lex.search("force majeure", exact_phrase="force majeure")
    assert len(hits) >= 1


def test_09_metadata_filtering_by_domain_and_court(memory_manager):
    lex = LexicalRetriever(memory_manager)
    hits = lex.filter_by_metadata(legal_domain="LINGKUNGAN", court_id="PN-SBY")
    assert len(hits) >= 1
    assert all(h["legal_domain"] == "LINGKUNGAN" for h in hits)


def test_10_metadata_filtering_date_range(memory_manager):
    lex = LexicalRetriever(memory_manager)
    hits = lex.filter_by_metadata(decision_date_from="2020-01-01", decision_date_to="2023-12-31")
    assert all(h["decision_date"] >= "2020-01-01" for h in hits if h["decision_date"])


def test_11_verification_status_filtering(memory_manager):
    lex = LexicalRetriever(memory_manager)
    hits = lex.search("wanprestasi", allowed_verification_statuses=["VERIFIED"])
    assert all(h["verification_status"] == "VERIFIED" for h in hits)


def test_12_rejected_records_excluded_from_lexical(memory_manager):
    lex = LexicalRetriever(memory_manager)
    hits = lex.search("bukti laboratorium")
    assert all(h["memory_id"] != "JPAIS-MEM-000019" for h in hits)


def test_13_synthetic_separation_flag(memory_manager):
    lex = LexicalRetriever(memory_manager)
    hits = lex.search("wanprestasi", include_synthetic=False)
    assert hits == []
