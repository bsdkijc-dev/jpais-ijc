"""Tests 25-30: Temporal Legal Retrieval & Historical Law Versioning."""
from context_engine.temporal_checker import check_temporal_context
from src.temporal_retriever import TemporalRetriever


def test_25_historical_provision_applicable_in_2018(memory_manager):
    tr = TemporalRetriever(memory_manager)
    res = tr.check_provision_at_date("PROV-SYNTH-001", "2018-11-15")
    assert res["applicability_status"] == "APPLICABLE_ON_DATE"
    assert res["is_applicable"] is True


def test_26_modern_provision_not_retroactive_to_2018(memory_manager):
    tr = TemporalRetriever(memory_manager)
    res = tr.check_provision_at_date("PROV-SYNTH-002", "2018-11-15")
    assert res["applicability_status"] == "NOT_YET_IN_FORCE_ON_DATE"
    assert res["is_applicable"] is False


def test_27_superseded_provision_in_2021(memory_manager):
    tr = TemporalRetriever(memory_manager)
    res = tr.check_provision_at_date("PROV-SYNTH-001", "2021-07-20")
    assert res["applicability_status"] == "SUPERSEDED_BEFORE_DATE"
    assert res["is_applicable"] is False


def test_28_trace_amendment_and_repeal_chain(memory_manager):
    tr = TemporalRetriever(memory_manager)
    chain = tr.trace_provision_history("PROV-SYNTH-004")
    assert [c["provision_id"] for c in chain] == ["PROV-SYNTH-003", "PROV-SYNTH-004"]


def test_29_uncertain_effective_date_marked(memory_manager):
    tr = TemporalRetriever(memory_manager)
    res = tr.check_provision_at_date("PROV-SYNTH-006", "2023-01-01")
    assert res["applicability_status"] == "UNCERTAIN"
    assert res["is_applicable"] is None


def test_30_temporal_conflict_warning_on_historical_judgment(memory_manager):
    tr = TemporalRetriever(memory_manager)
    rec = memory_manager.get_memory_record("JPAIS-MEM-000001")
    chk = check_temporal_context(tr, [rec], target_date="2018-11-15")
    assert any("historical provision" in w for w in chk["temporal_warnings"])
