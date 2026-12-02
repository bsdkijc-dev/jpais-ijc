"""Tests for provenance completeness, source hashes, and passage linkage."""

from src.annotation_connector import annotation_record_to_node
from src.classification_connector import classification_record_to_node
from src.provenance_manager import audit_provenance, compute_sha256_bytes
from src.taxonomy_connector import taxonomy_record_to_node


def test_mvp_provenance_audit(mvp_backend):
    audit = audit_provenance(mvp_backend)
    assert audit["total_relationships"] > 0
    assert len(audit["missing_hash_or_doc"]) == 0
    assert len(audit["broken_passage_refs"]) == 0
    assert audit["ai_suggested_count"] >= 1
    assert audit["unverified_count"] >= 1


def test_source_hash_preservation(mvp_backend):
    j = mvp_backend.get_node("SYN-JUD-001")
    assert j is not None
    assert len(j.properties["source_hash"]) == 64
    assert compute_sha256_bytes(b"DOC-SYN-JUD-001") == j.properties["source_hash"]


def test_source_passage_linkage(mvp_backend):
    rels = [r for r in mvp_backend.get_all_relationships("GROUNDED_IN")]
    assert len(rels) >= 1
    assert rels[0].source_passage_id == "SYN-PASS-002"
    assert mvp_backend.get_node(rels[0].source_passage_id) is not None


def test_annotation_and_taxonomy_connectors():
    ann = annotation_record_to_node(
        {"annotation_id": "ANN-1", "judgment_id": "SYN-JUD-001", "assertion_origin": "HUMAN_VERIFIED", "verification_status": "VERIFIED"}
    )
    tax = taxonomy_record_to_node({"taxonomy_concept_id": "TAX-1", "preferred_label": "Synthetic Tax"})
    cls = classification_record_to_node(
        {"classification_id": "CLS-1", "judgment_id": "SYN-JUD-001", "assertion_origin": "RULE_BASED_EXTRACTED", "verification_status": "PENDING_HUMAN_REVIEW"}
    )
    assert ann.node_type == "Annotation"
    assert tax.node_type == "TaxonomyConcept"
    assert cls.node_type == "Classification"
