"""Shared pytest fixtures for synthetic PDF and SQLite corpus testing."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Callable

import pytest
from PIL import Image
from pypdf import PdfWriter
from reportlab.pdfgen import canvas

from services.corpus_registry import get_connection, init_database, register_source


@pytest.fixture
def db_conn(tmp_path: Path) -> sqlite3.Connection:
    db_path = tmp_path / "test_corpus.db"
    init_database(db_path)
    conn = get_connection(db_path)
    yield conn
    conn.close()


@pytest.fixture
def synthetic_source(db_conn: sqlite3.Connection) -> str:
    source_id = "SRC-SYN-MA-001"
    register_source(
        db_conn,
        {
            "source_id": source_id,
            "institution_name": "Mahkamah Agung Republik Indonesia (Synthetic Test)",
            "source_name": "Synthetic Direktori Putusan Fixture",
            "source_type": "SYNTHETIC_TEST_SOURCE",
            "official_domain": "putusan-synthetic.local",
            "source_url": "https://putusan-synthetic.local/putusan/test",
            "jurisdiction": "Indonesia",
            "available_document_types": "Putusan (Synthetic)",
            "access_method": "LOCAL_FILE_IMPORT",
            "access_conditions": "Synthetic test fixture only",
            "collection_permission_status": "APPROVED_FOR_MANUAL_ACCESS",
            "rate_limit_requirements": "N/A",
            "terms_review_status": "PENDING_GOVERNANCE_APPROVAL",
            "last_assessed_at": "2026-12-11T00:00:00Z",
            "assessment_evidence": "Synthetic unit test source",
            "source_reliability_status": "PROVISIONALLY_VERIFIED",
            "reviewer_role": "Test Operator",
            "is_synthetic": True,
        },
        actor_id="test_setup",
    )
    return source_id


@pytest.fixture
def make_text_pdf(tmp_path: Path) -> Callable[[str, str], Path]:
    def _make(filename: str, text: str) -> Path:
        out = tmp_path / filename
        c = canvas.Canvas(str(out))
        y = 750
        for line in text.splitlines():
            c.drawString(50, y, line)
            y -= 18
        c.showPage()
        c.save()
        return out

    return _make


@pytest.fixture
def make_image_pdf(tmp_path: Path) -> Callable[[str], Path]:
    def _make(filename: str) -> Path:
        img_path = tmp_path / f"{filename}.png"
        pdf_path = tmp_path / filename
        img = Image.new("RGB", (200, 200), color=(240, 240, 240))
        img.save(img_path)
        c = canvas.Canvas(str(pdf_path))
        c.drawImage(str(img_path), 50, 500, width=100, height=100)
        c.showPage()
        c.save()
        return pdf_path

    return _make


@pytest.fixture
def make_encrypted_pdf(tmp_path: Path, make_text_pdf: Callable[[str, str], Path]) -> Callable[[str], Path]:
    def _make(filename: str) -> Path:
        plain = make_text_pdf(f"plain_{filename}", "Confidential synthetic text")
        out = tmp_path / filename
        writer = PdfWriter(clone_from=str(plain))
        writer.encrypt("secret123")
        with out.open("wb") as f:
            writer.write(f)
        return out

    return _make
