"""Tests 31-35: Multi-Channel Retrieval Fusion & Authority Guardrails."""
from src.ranking_engine import RankingEngine


def test_31_rrf_fusion_combines_channels(memory_manager):
    r1 = memory_manager.get_memory_record("JPAIS-MEM-000001")
    r2 = memory_manager.get_memory_record("JPAIS-MEM-000002")
    fused = RankingEngine.fuse_rrf({"lexical": [r1, r2], "semantic": [r2, r1]})
    assert len(fused) == 2
    assert set(fused[0]["channels_hit"]) == {"lexical", "semantic"}


def test_32_human_verified_outranks_ai_suggested(memory_manager):
    ai_rec = memory_manager.get_memory_record("JPAIS-MEM-000013")
    ver_rec = memory_manager.get_memory_record("JPAIS-MEM-000001")
    # Even if AI_SUGGESTED is rank 1 in multiple channels, VERIFIED must outrank it
    fused = RankingEngine.fuse_rrf(
        {"lexical": [ai_rec, ver_rec], "semantic": [ai_rec], "graph": [ai_rec]},
        enforce_authority_guardrail=True,
    )
    assert fused[0]["memory_id"] == "JPAIS-MEM-000001"
    assert fused[1]["memory_id"] == "JPAIS-MEM-000013"


def test_33_disputed_ranked_below_verified(memory_manager):
    disp = memory_manager.get_memory_record("JPAIS-MEM-000014")
    ver = memory_manager.get_memory_record("JPAIS-MEM-000005")
    fused = RankingEngine.fuse_rrf({"lexical": [disp, ver]})
    assert fused[0]["verification_status"] == "VERIFIED"


def test_34_rejected_excluded_during_fusion(memory_manager):
    rej = memory_manager.get_memory_record("JPAIS-MEM-000019")
    ver = memory_manager.get_memory_record("JPAIS-MEM-000007")
    fused = RankingEngine.fuse_rrf({"lexical": [rej, ver]})
    assert all(r["memory_id"] != "JPAIS-MEM-000019" for r in fused)


def test_35_authority_tier_and_rrf_score_recorded(memory_manager):
    ver = memory_manager.get_memory_record("JPAIS-MEM-000001")
    fused = RankingEngine.fuse_rrf({"lexical": [ver]})
    assert fused[0]["authority_tier"] == 5
    assert fused[0]["rrf_score"] > 0
