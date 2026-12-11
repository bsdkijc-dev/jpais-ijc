"""Tests 8, 14: evidence vs judicial reasoning separation and disposition extraction validation."""

from __future__ import annotations


def test_evidence_and_judicial_reasoning_separation(synthetic_pipeline_result: dict) -> None:
    anns = synthetic_pipeline_result["annotations"]
    ev_anns = [a for a in anns if a["annotation_type"] == "EVIDENTIARY_MATERIAL"]
    rsn_anns = [a for a in anns if a["annotation_type"] == "JUDICIAL_REASONING"]
    assert len(ev_anns) >= 1
    assert len(rsn_anns) >= 1
    assert all(a["semantic_category"] == "EVIDENTIARY_MATERIAL" for a in ev_anns)
    assert all(a["semantic_category"] == "JUDICIAL_REASONING" for a in rsn_anns)


def test_disposition_extraction_validation(synthetic_pipeline_result: dict) -> None:
    anns = synthetic_pipeline_result["annotations"]
    disp_anns = [a for a in anns if a["annotation_type"] == "DISPOSITION"]
    assert len(disp_anns) >= 1
    assert any(d["content"].get("outcome_category") == "CLAIM_GRANTED_IN_PART" for d in disp_anns)
