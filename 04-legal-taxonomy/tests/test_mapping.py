"""Tests for legacy mappings, ambiguous mappings, and metadata/annotation integration."""

from __future__ import annotations

from pathlib import Path
import yaml

from src.legacy_mapper import LegacyMapper, validate_mappings
from src.taxonomy_manager import TaxonomyManager


def test_23_legacy_mapping_dry_run_does_not_mutate_db(empty_conn, tmp_path: Path):
    mfile = tmp_path / "m.yaml"
    mfile.write_text(yaml.safe_dump({
        "mappings": [{
            "legacy_record_id": "LEG-TEST-1",
            "legacy_label": "Pidana",
            "legacy_source": "TEST",
            "proposed_concept_id": "UNMAPPED",
            "mapping_type": "EXACT_MATCH",
            "mapping_rationale": "Test",
            "mapping_confidence": 0.9,
            "review_status": "PENDING_HUMAN_REVIEW",
        }]
    }), encoding="utf-8")
    mapper = LegacyMapper(empty_conn)
    res = mapper.import_mappings_file(mfile, dry_run=True)
    assert res["dry_run"] is True
    assert res["accepted"] == 1
    cnt = empty_conn.execute("SELECT COUNT(*) FROM taxonomy_mappings").fetchone()[0]
    assert cnt == 0


def test_24_ambiguous_mapping_cannot_auto_approve(seeded_conn, tmp_path: Path):
    mfile = tmp_path / "amb.yaml"
    mfile.write_text(yaml.safe_dump({
        "mappings": [{
            "legacy_record_id": "LEG-AMB-1",
            "legacy_label": "Campuran",
            "legacy_source": "TEST",
            "proposed_concept_id": "JPAIS-TAX-000001",
            "mapping_type": "AMBIGUOUS",
            "mapping_rationale": "Uncertain",
            "mapping_confidence": 0.2,
            "review_status": "APPROVED",
            "reviewer": None,
        }]
    }), encoding="utf-8")
    mapper = LegacyMapper(seeded_conn)
    res = mapper.import_mappings_file(mfile, dry_run=False)
    assert res["rejected"] == 1


def test_25_validate_mappings_catches_invalid_target(seeded_conn):
    seeded_conn.execute(
        """
        INSERT INTO taxonomy_mappings (
            legacy_record_id, legacy_label, legacy_source, proposed_concept_id,
            mapping_type, mapping_rationale, mapping_confidence, review_status
        ) VALUES ('LEG-BAD', 'Bad', 'TEST', 'JPAIS-TAX-888888', 'EXACT_MATCH', '', 0.9, 'PENDING_HUMAN_REVIEW')
        """
    )
    issues = validate_mappings(seeded_conn)
    assert any(i.code == "INVALID_MAPPING_TARGET" for i in issues)


def test_26_metadata_and_annotation_integration_links(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    mgr.link_metadata("META-SYN-001", "legal_domain", "JPAIS-TAX-000001", confidence=0.95)
    mgr.link_annotation("ANN-SYN-001", "Alat Bukti Surat", "JPAIS-TAX-000027", mapping_type="EXACT_MATCH")
    m_cnt = seeded_conn.execute("SELECT COUNT(*) FROM metadata_taxonomy_links").fetchone()[0]
    a_cnt = seeded_conn.execute("SELECT COUNT(*) FROM annotation_taxonomy_links").fetchone()[0]
    assert m_cnt == 1
    assert a_cnt == 1
