"""Tests 7, 19, 20: fact vs argument separation, duplicate detection, conflict detection."""

from __future__ import annotations

import copy

from annotation.annotation_merger import detect_duplicates_and_conflicts
from extraction.fact_extractor import extract_facts
from extraction.party_argument_extractor import extract_party_positions
from extraction.passage_segmenter import segment_passages


def test_party_allegation_and_court_finding_separation() -> None:
    text = (
        "TENTANG DUDUK PERKARA\n"
        "Penggugat mendalilkan bahwa Tergugat tidak membayar utang.\n\n"
        "TENTANG PERTIMBANGAN HUKUM\n"
        "Majelis Hakim menetapkan bahwa terbukti bahwa Tergugat telah melampaui batas waktu.\n"
    )
    passages = segment_passages(text, document_id="SYN-DOC-1", judgment_id="SYN-JDG-1")
    party_items = extract_party_positions(passages)
    fact_items = extract_facts(passages)

    assert any(p["annotation_type"] == "PARTY_ALLEGATION" for p in party_items)
    assert not any(p["annotation_type"] == "COURT_FINDING" for p in party_items)
    assert any(f["annotation_type"] == "COURT_FINDING" and f["determined_by_court"] is True for f in fact_items)
    assert any(f.get("fact_category") == "ALLEGED_FACT" and f["determined_by_court"] is False for f in fact_items)


def test_duplicate_and_conflicting_annotation_detection(synthetic_pipeline_result: dict) -> None:
    anns = synthetic_pipeline_result["annotations"]
    assert len(anns) >= 2
    dup = copy.deepcopy(anns[0])
    dup["annotation_id"] = "ANN-DUP-001"

    # Create a semantic collision on the same passage hash
    conflict_ann = copy.deepcopy(anns[0])
    conflict_ann["annotation_id"] = "ANN-CONF-001"
    conflict_ann["annotation_type"] = "PARTY_ALLEGATION"
    conflict_ann2 = copy.deepcopy(anns[0])
    conflict_ann2["annotation_id"] = "ANN-CONF-002"
    conflict_ann2["annotation_type"] = "COURT_FINDING"

    res = detect_duplicates_and_conflicts([anns[0], dup, conflict_ann, conflict_ann2])
    assert len(res["duplicates"]) >= 1
    assert any(c["conflict_type"] == "ALLEGATION_VS_FINDING_COLLISION" for c in res["conflicts"])
