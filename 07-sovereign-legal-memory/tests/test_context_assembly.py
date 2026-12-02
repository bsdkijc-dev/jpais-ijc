"""Tests 41-45: Structured Legal Context Assembly, Role Separation & Conflict Detection."""
from context_engine.conflict_detector import detect_conflicts_and_gaps
from context_engine.context_validator import validate_context
from context_engine.evidence_selector import select_and_separate_evidence


def test_41_context_assembly_10_sections(orchestrator):
    res = orchestrator.retrieve("wanprestasi kontrak pengadaan 2018", top_k=6)
    ctx = res["structured_context"]
    val = validate_context(ctx)
    assert val["valid"] is True
    assert val["missing_keys"] == []


def test_42_role_separation_preserved(memory_manager):
    recs = [
        memory_manager.get_memory_record("JPAIS-MEM-000002"),  # LEGAL_ISSUE
        memory_manager.get_memory_record("JPAIS-MEM-000003"),  # PARTY_ARGUMENT
        memory_manager.get_memory_record("JPAIS-MEM-000004"),  # JUDICIAL_REASONING
        memory_manager.get_memory_record("JPAIS-MEM-000015"),  # OUTCOME
        memory_manager.get_memory_record("JPAIS-MEM-000013"),  # AI_SUGGESTED
    ]
    buckets = select_and_separate_evidence(recs)
    assert len(buckets["legal_issues"]) == 1
    assert len(buckets["party_arguments"]) == 1
    assert len(buckets["judicial_reasoning"]) == 1
    assert len(buckets["judicial_conclusions"]) == 1
    assert len(buckets["ai_suggested"]) == 1


def test_43_ai_suggested_quarantined_from_verified_buckets(orchestrator):
    res = orchestrator.retrieve("denda maksimal 100% keterlambatan vendor", top_k=8)
    val = validate_context(res["structured_context"])
    assert val["mixing_violations"] == []


def test_44_conflicting_source_and_regime_detection(memory_manager):
    disp = memory_manager.get_memory_record("JPAIS-MEM-000014")
    j2018 = memory_manager.get_memory_record("JPAIS-MEM-000001")
    j2021 = memory_manager.get_memory_record("JPAIS-MEM-000005")
    findings = detect_conflicts_and_gaps([disp, j2018, j2021], {"ambiguities": []})
    types = {f["type"] for f in findings}
    assert "CONFLICTING_ANNOTATION" in types
    assert "REGIME_TRANSITION_SPAN" in types


def test_45_missing_evidence_handling(orchestrator):
    res = orchestrator.retrieve("xyzzyplughnonexistent99999", top_k=5)
    assert res["verification_status"] == "NO_EVIDENCE"
    assert any("No matching records" in lim for lim in res["limitations"])
