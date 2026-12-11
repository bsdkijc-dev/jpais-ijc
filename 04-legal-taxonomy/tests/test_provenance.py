"""Tests for provenance validation, legal sources, and approval gates."""

from __future__ import annotations

import pytest

from src.models import ConceptModel
from src.provenance_validator import validate_provenance
from src.taxonomy_manager import TaxonomyManager


def test_17_provenance_missing_source_detected(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    c = ConceptModel(
        concept_id="JPAIS-TAX-000200",
        scheme_id="JPAIS-SCHEME-LEGAL-ISSUE",
        preferred_label="Isu Tanpa Sumber",
        definition="Concept without source",
        domain="general",
        concept_type="LEGAL_ISSUE",
        source_references=[],
        provenance=[],
    )
    mgr.create_concept(c)
    issues = validate_provenance(seeded_conn)
    codes = {(i.concept_id, i.code) for i in issues}
    assert ("JPAIS-TAX-000200", "MISSING_PROVENANCE") in codes
    assert ("JPAIS-TAX-000200", "MISSING_LEGAL_SOURCE_REF") in codes


def test_18_cannot_approve_concept_without_verified_source(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    with pytest.raises(ValueError, match="VERIFIED"):
        mgr.record_human_review(
            "JPAIS-TAX-000002",
            reviewer_role="HUMAN_LEGAL_EXPERT",
            decision="APPROVE",
            rationale="Attempting approval on unverified source",
        )


def test_19_approved_concept_with_unverified_source_flagged_by_validator(seeded_conn):
    seeded_conn.execute(
        "UPDATE concepts SET status = 'APPROVED' WHERE concept_id = 'JPAIS-TAX-000002'"
    )
    issues = validate_provenance(seeded_conn)
    assert any(
        i.concept_id == "JPAIS-TAX-000002" and i.code == "UNVERIFIED_APPROVED_CONCEPT"
        for i in issues
    )
