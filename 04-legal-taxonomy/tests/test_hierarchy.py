"""Tests for hierarchical navigation, cycle detection, and orphan detection."""

from __future__ import annotations

from src.hierarchy_validator import validate_hierarchy
from src.models import RelationshipModel
from src.taxonomy_manager import TaxonomyManager


def test_14_hierarchical_ancestor_navigation(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    ancestors = mgr.get_ancestors("JPAIS-TAX-000036")  # Pengadilan Negeri
    assert ancestors == ["JPAIS-TAX-000035", "JPAIS-TAX-000034"]


def test_15_cycle_detection(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    # Create cycle: Mahkamah Agung -> BROADER -> Pengadilan Negeri
    mgr.add_relationship(RelationshipModel(
        relationship_id="REL-CYCLE",
        source_concept_id="JPAIS-TAX-000034",
        target_concept_id="JPAIS-TAX-000036",
        relationship_type="BROADER",
    ))
    issues = validate_hierarchy(seeded_conn)
    assert any(i.code == "HIERARCHICAL_CYCLE" for i in issues)


def test_16_orphan_detection_reports_warnings(seeded_conn):
    issues = validate_hierarchy(seeded_conn)
    assert any(i.code == "ORPHAN_CONCEPT" and i.severity == "WARNING" for i in issues)
