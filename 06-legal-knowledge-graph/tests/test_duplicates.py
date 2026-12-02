"""Tests for duplicate detection and entity resolution safeguards."""

from src.duplicate_detector import detect_duplicates
from src.node_builder import build_node
from src.relationship_builder import build_relationship


def test_mvp_has_no_duplicate_judgments_or_rels(mvp_backend):
    dups = detect_duplicates(mvp_backend)
    assert dups["duplicate_judgments"] == []
    assert dups["duplicate_relationships"] == []


def test_duplicate_judgment_detected(empty_backend):
    for jid in ("SYN-J-A", "SYN-J-B"):
        empty_backend.upsert_node(
            build_node(
                "Judgment",
                {
                    "judgment_id": jid,
                    "source_identifier": jid,
                    "court_id": "SYN-C-1",
                    "case_number": "123/SYN/2025",
                    "decision_date": "2025-01-01",
                    "source_document_id": f"DOC-{jid}",
                    "source_hash": "a" * 64,
                },
            )
        )
    dups = detect_duplicates(empty_backend)
    assert len(dups["duplicate_judgments"]) == 1


def test_similar_labels_flagged_not_silently_merged(empty_backend):
    empty_backend.upsert_node(build_node("LegalConcept", {"concept_id": "C-1", "preferred_label": "Good Faith"}))
    empty_backend.upsert_node(build_node("LegalConcept", {"concept_id": "C-2", "preferred_label": "good faith"}))
    dups = detect_duplicates(empty_backend)
    assert len(dups["similar_label_candidates"]) == 1
    # Both distinct nodes remain preserved
    assert len(empty_backend.get_all_nodes("LegalConcept")) == 2


def test_duplicate_relationship_signature_detected(empty_backend):
    j = build_node(
        "Judgment",
        {
            "judgment_id": "J1",
            "source_identifier": "J1",
            "court_id": "C1",
            "case_number": "1/2025",
            "decision_date": "2025-01-01",
            "source_document_id": "D1",
            "source_hash": "a" * 64,
        },
    )
    c = build_node("Court", {"court_id": "C1", "court_name": "Court 1"})
    empty_backend.upsert_node(j)
    empty_backend.upsert_node(c)
    r1 = build_relationship("DECIDED_BY", j, c, "D1", "a" * 64, "HUMAN_VERIFIED", "m", 1.0, "VERIFIED", relationship_id="R1")
    r2 = build_relationship("DECIDED_BY", j, c, "D1", "a" * 64, "HUMAN_VERIFIED", "m", 1.0, "VERIFIED", relationship_id="R2")
    empty_backend.upsert_relationship(r1)
    empty_backend.upsert_relationship(r2)
    dups = detect_duplicates(empty_backend)
    assert len(dups["duplicate_relationships"]) == 1
