"""Tests for concepts, labels, versioning, governance, and DB constraints."""

from __future__ import annotations

import sqlite3
import pytest

from src.concept_validator import validate_concepts
from src.models import ConceptModel, LegalSourceModel, ProvenanceRecord
from src.taxonomy_manager import TaxonomyManager


def test_01_concept_creation_and_retrieval(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    c = ConceptModel(
        concept_id="JPAIS-TAX-000100",
        scheme_id="JPAIS-SCHEME-LEGAL-DOMAIN",
        preferred_label="Hukum Ketenagakerjaan",
        english_label="Labour Law",
        alternative_labels=["Perburuhan"],
        definition="Bidang hukum hubungan industrial dan ketenagakerjaan.",
        domain="civil",
        concept_type="LEGAL_DOMAIN",
        source_references=["JPAIS-SRC-0002"],
        provenance=[ProvenanceRecord(source_id="JPAIS-SRC-0002", verification_status="UNVERIFIED")],
    )
    created = mgr.create_concept(c)
    assert created.concept_id == "JPAIS-TAX-000100"
    assert created.preferred_label == "Hukum Ketenagakerjaan"


def test_02_concept_update_preserves_stable_id_and_version_history(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    updated = mgr.update_concept(
        "JPAIS-TAX-000001",
        preferred_label="Hukum Pidana Umum",
        new_version="1.0.1",
        change_type="LABEL_UPDATE",
        change_description="Clarified general criminal law label",
    )
    assert updated.concept_id == "JPAIS-TAX-000001"
    assert updated.preferred_label == "Hukum Pidana Umum"
    assert "Hukum Pidana" in updated.alternative_labels
    versions = seeded_conn.execute(
        "SELECT * FROM concept_versions WHERE concept_id = 'JPAIS-TAX-000001'"
    ).fetchall()
    assert len(versions) == 2


def test_03_preferred_and_alternative_label_resolution(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    res_pref = mgr.resolve_label("Hukum Pidana")
    res_alt = mgr.resolve_label("Pidsus")
    assert any(c.concept_id == "JPAIS-TAX-000001" for c in res_pref)
    assert any(c.concept_id == "JPAIS-TAX-000010" for c in res_alt)


def test_04_language_handling_rejects_invalid_language(seeded_conn):
    seeded_conn.execute("PRAGMA foreign_keys = ON;")
    seeded_conn.execute(
        """
        INSERT INTO concepts (
            concept_id, scheme_id, preferred_label_id, preferred_label,
            domain, concept_type, language, taxonomy_version, status,
            review_status, is_synthetic, created_at, updated_at
        ) VALUES (
            'JPAIS-TAX-000101', 'JPAIS-SCHEME-LEGAL-DOMAIN', 'fr', 'Droit Pénal',
            'criminal', 'LEGAL_DOMAIN', 'fr', '1.0.0', 'PROPOSED',
            'PENDING_HUMAN_REVIEW', 0, '2026-12-11T00:00:00Z', '2026-12-11T00:00:00Z'
        )
        """
    )
    issues = validate_concepts(seeded_conn)
    assert any(i.code == "INVALID_LANGUAGE_TAG" for i in issues)


def test_05_duplicate_preferred_label_rejected_by_db_constraint(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    dup = ConceptModel(
        concept_id="JPAIS-TAX-000102",
        scheme_id="JPAIS-SCHEME-LEGAL-DOMAIN",
        preferred_label="Hukum Pidana",
        definition="Duplicate label test",
        domain="criminal",
        concept_type="LEGAL_DOMAIN",
    )
    with pytest.raises(sqlite3.IntegrityError):
        mgr.create_concept(dup)


def test_06_duplicate_candidate_detection(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    c = ConceptModel(
        concept_id="JPAIS-TAX-000103",
        scheme_id="JPAIS-SCHEME-CASE-TYPE",
        preferred_label="Hukum Pidana",  # Same label in another scheme
        definition="Cross-scheme duplicate label test",
        domain="criminal",
        concept_type="CASE_TYPE",
    )
    mgr.create_concept(c)
    dups = mgr.find_duplicate_label_candidates()
    assert any(d["norm_label"] == "hukum pidana" for d in dups)


def test_07_invalid_concept_id_and_type_detected(seeded_conn):
    seeded_conn.execute(
        """
        INSERT INTO concepts (
            concept_id, scheme_id, preferred_label_id, preferred_label,
            domain, concept_type, language, taxonomy_version, status,
            review_status, is_synthetic, created_at, updated_at
        ) VALUES (
            'BAD-ID-1', 'JPAIS-SCHEME-LEGAL-DOMAIN', 'id', 'Konsep Salah',
            'criminal', 'BOGUS_TYPE', 'id', '1.0.0', 'PROPOSED',
            'PENDING_HUMAN_REVIEW', 0, '2026-12-11T00:00:00Z', '2026-12-11T00:00:00Z'
        )
        """
    )
    issues = validate_concepts(seeded_conn)
    codes = {i.code for i in issues}
    assert "INVALID_CONCEPT_ID" in codes
    assert "INVALID_CONCEPT_TYPE" in codes


def test_08_synthetic_data_labelling_enforced(seeded_conn):
    seeded_conn.execute(
        """
        INSERT INTO concepts (
            concept_id, scheme_id, preferred_label_id, preferred_label,
            domain, concept_type, language, taxonomy_version, status,
            review_status, is_synthetic, synthetic_notice, created_at, updated_at
        ) VALUES (
            'JPAIS-TAX-900099', 'JPAIS-SCHEME-LEGAL-ISSUE', 'id', 'Unlabelled Synthetic',
            'civil', 'SYNTHETIC_EXAMPLE', 'id', '1.0.0', 'DRAFT',
            'PENDING_HUMAN_REVIEW', 1, NULL, '2026-12-11T00:00:00Z', '2026-12-11T00:00:00Z'
        )
        """
    )
    issues = validate_concepts(seeded_conn)
    assert any(i.code == "UNLABELLED_SYNTHETIC_CONCEPT" for i in issues)


def test_09_human_approval_workflow_and_audit_logging(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    # First verify source
    mgr.upsert_legal_source(LegalSourceModel(
        source_id="JPAIS-SRC-0003",
        source_title="KUHAP",
        issuing_institution="RI",
        document_identifier="UU No. 8 Tahun 1981",
        verification_status="VERIFIED",
        reviewer_decision="APPROVED",
    ))
    approved = mgr.record_human_review(
        "JPAIS-TAX-000001",
        reviewer_role="HUMAN_LEGAL_EXPERT",
        decision="APPROVE",
        rationale="Verified against KUHAP.",
        source_examined="JPAIS-SRC-0003",
    )
    assert approved.status == "APPROVED"
    assert approved.review_status == "APPROVED_BY_HUMAN"
    logs = seeded_conn.execute(
        "SELECT * FROM taxonomy_audit_logs WHERE target_id = 'JPAIS-TAX-000001' AND action = 'HUMAN_REVIEW'"
    ).fetchall()
    assert len(logs) == 1
