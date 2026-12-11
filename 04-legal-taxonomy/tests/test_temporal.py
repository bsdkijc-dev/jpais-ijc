"""Tests for temporal validity, deprecated concepts, and version history."""

from __future__ import annotations

from src.models import ConceptModel, ProvenanceRecord
from src.taxonomy_manager import TaxonomyManager
from src.temporal_validator import validate_temporal


def test_20_valid_temporal_interval_passes(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    mgr.create_concept(ConceptModel(
        concept_id="JPAIS-TAX-000300",
        scheme_id="JPAIS-SCHEME-LEGISLATION",
        preferred_label="KUHP Lama (WvS)",
        definition="Kitab Undang-Undang Hukum Pidana historis.",
        domain="criminal",
        concept_type="LEGISLATION_INSTRUMENT",
        valid_from="1946-02-26",
        valid_until="2026-01-02",
        source_references=["JPAIS-SRC-0003"],
        provenance=[ProvenanceRecord(source_id="JPAIS-SRC-0003", verification_status="UNVERIFIED")],
    ))
    issues = validate_temporal(seeded_conn)
    assert not any(i.concept_id == "JPAIS-TAX-000300" for i in issues)


def test_21_invalid_temporal_interval_detected(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    mgr.create_concept(ConceptModel(
        concept_id="JPAIS-TAX-000301",
        scheme_id="JPAIS-SCHEME-LEGISLATION",
        preferred_label="Interval Salah",
        definition="Invalid temporal range test.",
        domain="criminal",
        concept_type="LEGISLATION_INSTRUMENT",
        valid_from="2025-01-01",
        valid_until="2020-01-01",
        source_references=["JPAIS-SRC-0003"],
        provenance=[ProvenanceRecord(source_id="JPAIS-SRC-0003", verification_status="UNVERIFIED")],
    ))
    issues = validate_temporal(seeded_conn)
    assert any(
        i.concept_id == "JPAIS-TAX-000301" and i.code == "INVALID_TEMPORAL_INTERVAL"
        for i in issues
    )


def test_22_deprecated_concept_in_approved_mapping_detected(seeded_conn):
    seeded_conn.execute(
        "UPDATE concepts SET status = 'DEPRECATED' WHERE concept_id = 'JPAIS-TAX-000001'"
    )
    seeded_conn.execute(
        "UPDATE taxonomy_mappings SET review_status = 'APPROVED' WHERE legacy_record_id = 'LEG-SYN-001'"
    )
    issues = validate_temporal(seeded_conn)
    assert any(i.code == "DEPRECATED_CONCEPT_IN_ACTIVE_MAPPING" for i in issues)
