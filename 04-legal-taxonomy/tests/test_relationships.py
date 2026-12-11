"""Tests for relationship integrity and contradiction detection."""

from __future__ import annotations

from src.hierarchy_validator import validate_hierarchy
from src.models import RelationshipModel
from src.taxonomy_manager import TaxonomyManager


def test_10_relationship_integrity_passes_on_seed(seeded_conn):
    issues = validate_hierarchy(seeded_conn)
    errors = [i for i in issues if i.severity == "ERROR"]
    assert errors == []


def test_11_self_referential_relationship_detected(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    mgr.add_relationship(RelationshipModel(
        relationship_id="REL-SELF",
        source_concept_id="JPAIS-TAX-000001",
        target_concept_id="JPAIS-TAX-000001",
        relationship_type="BROADER",
    ))
    issues = validate_hierarchy(seeded_conn)
    assert any(i.code == "SELF_REFERENTIAL_RELATIONSHIP" for i in issues)


def test_12_contradictory_relationship_detected(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    mgr.add_relationship(RelationshipModel(
        relationship_id="REL-CONTRA",
        source_concept_id="JPAIS-TAX-000010",
        target_concept_id="JPAIS-TAX-000001",
        relationship_type="NARROWER",
    ))
    issues = validate_hierarchy(seeded_conn)
    assert any(i.code == "CONTRADICTORY_RELATIONSHIP" for i in issues)


def test_13_broken_relationship_ref_detected(seeded_conn):
    seeded_conn.execute("PRAGMA foreign_keys = OFF;")
    seeded_conn.execute(
        """
        INSERT INTO concept_relationships (
            relationship_id, source_concept_id, target_concept_id, relationship_type, rationale, status
        ) VALUES ('REL-BROKEN', 'JPAIS-TAX-000001', 'JPAIS-TAX-999999', 'RELATED', '', 'PROPOSED')
        """
    )
    issues = validate_hierarchy(seeded_conn)
    assert any(i.code == "BROKEN_RELATIONSHIP_REF" for i in issues)
