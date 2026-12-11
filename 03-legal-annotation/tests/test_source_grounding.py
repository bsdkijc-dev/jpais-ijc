"""Tests 4-6, 25: missing source evidence, invalid page ref, fabricated source ref, source text integrity."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from annotation.annotation_validator import validate_annotation
from services.provenance_service import verify_source_evidence_integrity


EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_annotation.json"


def test_missing_source_evidence_rejected() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    record["source_evidence"] = []
    ok, errors = validate_annotation(record)
    assert ok is False
    assert any("source_evidence" in e or "non-empty" in e for e in errors)


def test_invalid_page_reference_rejected() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    bad = copy.deepcopy(record)
    bad["source_evidence"][0]["page_number"] = 99
    ok, errors = verify_source_evidence_integrity(bad["source_evidence"][0], total_pages=5)
    assert ok is False
    assert any("out-of-range page_number" in e for e in errors)


def test_fabricated_source_reference_detected() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    doc_text = "Putusan sintetis yang asli tidak memuat kalimat palsu."
    ok, errors = validate_annotation(record, full_document_text=doc_text)
    assert ok is False
    assert any("Fabricated source reference" in e for e in errors)


def test_source_text_hash_integrity_violation_detected() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    tampered = copy.deepcopy(record)
    tampered["source_evidence"][0]["source_text"] = "Altered text without updating hash"
    ok, errors = verify_source_evidence_integrity(tampered["source_evidence"][0])
    assert ok is False
    assert any("source_text_hash mismatch" in e for e in errors)
