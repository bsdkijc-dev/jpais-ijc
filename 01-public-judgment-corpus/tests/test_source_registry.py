"""Tests for official source registry and collection permission gates."""

from __future__ import annotations

from pathlib import Path
import sqlite3

import pytest

from collectors.approved_source_collector import collect_from_approved_source
from services.corpus_registry import register_source, update_source_status


def test_valid_official_source_registration(db_conn: sqlite3.Connection) -> None:
    """Test 1: Valid official source registration succeeds and is auditable."""
    src_id = register_source(
        db_conn,
        {
            "source_id": "SRC-MA-RI-001",
            "institution_name": "Mahkamah Agung Republik Indonesia",
            "source_name": "Direktori Putusan Mahkamah Agung RI",
            "source_type": "OFFICIAL_DIRECTORY",
            "official_domain": "putusan3.mahkamahagung.go.id",
            "source_url": "https://putusan3.mahkamahagung.go.id/",
            "jurisdiction": "Indonesia",
            "available_document_types": "Putusan, Penetapan",
            "access_method": "MANUAL_REGISTRATION",
            "access_conditions": "HTTP/2 403 WAF observed; manual access only pending review",
            "collection_permission_status": "ACCESS_REVIEW_REQUIRED",
            "terms_review_status": "PENDING_GOVERNANCE_APPROVAL",
            "source_reliability_status": "VERIFIED_OFFICIAL",
            "reviewer_role": "Governance Lead",
            "is_synthetic": False,
        },
        actor_id="operator_1",
    )
    row = db_conn.execute("SELECT * FROM sources WHERE source_id = ?", (src_id,)).fetchone()
    assert row is not None
    assert row["collection_permission_status"] == "ACCESS_REVIEW_REQUIRED"


def test_unverified_source_cannot_become_approved(db_conn: sqlite3.Connection) -> None:
    """Test 2: Unverified source cannot be registered or updated to approved status."""
    with pytest.raises(ValueError, match="Unverified source"):
        register_source(
            db_conn,
            {
                "source_id": "SRC-UNVER-001",
                "institution_name": "Unknown Blog",
                "source_name": "Unverified Mirror",
                "source_type": "AUTHORISED_PUBLIC_REPO",
                "official_domain": "unverified.example.org",
                "source_url": "https://unverified.example.org/docs",
                "jurisdiction": "Indonesia",
                "available_document_types": "PDF",
                "access_method": "UNASSESSED",
                "access_conditions": "Unknown",
                "collection_permission_status": "APPROVED_FOR_MANUAL_ACCESS",
                "source_reliability_status": "UNVERIFIED",
            },
        )

    register_source(
        db_conn,
        {
            "source_id": "SRC-UNVER-002",
            "institution_name": "Unknown Site",
            "source_name": "Unverified Site",
            "source_type": "AUTHORISED_PUBLIC_REPO",
            "official_domain": "unverified2.example.org",
            "source_url": "https://unverified2.example.org/",
            "jurisdiction": "Indonesia",
            "available_document_types": "PDF",
            "access_method": "UNASSESSED",
            "access_conditions": "Unknown",
            "collection_permission_status": "IDENTIFIED",
            "source_reliability_status": "UNVERIFIED",
        },
    )
    with pytest.raises(ValueError, match="Unverified source"):
        update_source_status(
            db_conn,
            "SRC-UNVER-002",
            "APPROVED_FOR_AUTOMATED_ACCESS",
            actor_id="operator_1",
            reviewer_role="Operator",
            evidence="Attempted bypass",
        )


def test_invalid_source_url_is_flagged(db_conn: sqlite3.Connection) -> None:
    """Test 3: Invalid source URL is rejected during registration."""
    with pytest.raises(ValueError, match="Invalid source_url"):
        register_source(
            db_conn,
            {
                "source_id": "SRC-BADURL-001",
                "institution_name": "Test Court",
                "source_name": "Bad URL Source",
                "source_type": "OFFICIAL_COURT_WEBSITE",
                "official_domain": "court.local",
                "source_url": "not-a-valid-url",
                "jurisdiction": "Indonesia",
                "available_document_types": "Putusan",
                "access_method": "MANUAL_REGISTRATION",
                "access_conditions": "N/A",
                "collection_permission_status": "IDENTIFIED",
                "source_reliability_status": "UNVERIFIED",
            },
        )


def test_unapproved_collection_is_blocked(db_conn: sqlite3.Connection, tmp_path: Path) -> None:
    """Test 14: Automated collection from unapproved source is blocked and logged."""
    register_source(
        db_conn,
        {
            "source_id": "SRC-BLOCKED-001",
            "institution_name": "Mahkamah Agung RI",
            "source_name": "Blocked Automated Source",
            "source_type": "OFFICIAL_DIRECTORY",
            "official_domain": "putusan3.mahkamahagung.go.id",
            "source_url": "https://putusan3.mahkamahagung.go.id/",
            "jurisdiction": "Indonesia",
            "available_document_types": "Putusan",
            "access_method": "MANUAL_REGISTRATION",
            "access_conditions": "Manual only; WAF 403",
            "collection_permission_status": "APPROVED_FOR_MANUAL_ACCESS",
            "source_reliability_status": "VERIFIED_OFFICIAL",
        },
    )
    with pytest.raises(PermissionError, match="not APPROVED_FOR_AUTOMATED_ACCESS"):
        collect_from_approved_source(
            db_conn,
            source_id="SRC-BLOCKED-001",
            target_url="https://putusan3.mahkamahagung.go.id/direktori/123.pdf",
            output_dir=tmp_path / "downloads",
            operator_id="collector_bot",
            dry_run=True,
        )

    evt = db_conn.execute(
        "SELECT event_status FROM collection_events WHERE source_id = 'SRC-BLOCKED-001'"
    ).fetchone()
    assert evt["event_status"] == "BLOCKED_UNAPPROVED"
