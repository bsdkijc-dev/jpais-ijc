"""Tests 1-6: Query Understanding Engine (normalisation, Indonesian/English, decomposition, ambiguity)."""
from query_engine.intent_classifier import classify_intent
from query_engine.query_normaliser import normalize_query
from query_engine.query_parser import parse_query
from query_engine.query_planner import build_query_plan


def test_01_query_normalisation_id_abbreviations():
    res = normalize_query("gugatan PMH dan PHK di PTUN")
    assert "perbuatan melawan hukum" in res["normalized_query"]
    assert "pemutusan hubungan kerja" in res["normalized_query"]


def test_02_indonesian_query_parsing():
    parsed = parse_query("Putusan wanprestasi kontrak di PN Jakarta Pusat tahun 2018")
    assert parsed["legal_domain"] == "PERDATA"
    assert parsed["court_id"] == "PN-JKT-PST"
    assert parsed["year"] == 2018
    assert parsed["language"] == "id"


def test_03_english_query_support():
    norm = normalize_query("breach of contract and electronic evidence")
    parsed = parse_query("compare breach of contract cases")
    assert "wanprestasi kontrak" in norm["normalized_query"]
    assert parsed["language"] == "en"
    assert parsed["requests_comparison"] is True


def test_04_intent_classification():
    assert classify_intent("bandingkan putusan wanprestasi 2018 dan 2021") == "COMPARE_JUDGMENTS"
    assert classify_intent("ketentuan mana yang berlaku pada tahun 2018") == "TEMPORAL_HISTORICAL"
    assert classify_intent("alat bukti elektronik hash") == "EVIDENCE_CATEGORY"


def test_05_query_decomposition_subqueries():
    plan = build_query_plan("hubungan putusan wanprestasi UU-SYNTH-2001 Pasal 12")
    assert plan["subqueries"]["max_graph_hops"] >= 2
    assert "UU-SYNTH-2001 PASAL 12" in plan["parsed"]["provisions"]


def test_06_ambiguous_query_preserves_alternatives():
    plan = build_query_plan("wanprestasi")
    assert len(plan["ambiguities"]) >= 1
    assert len(plan["alternative_interpretations"]) == 2
