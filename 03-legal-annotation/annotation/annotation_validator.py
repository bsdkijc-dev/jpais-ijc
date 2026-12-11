"""Schema, ontology, source-grounding, sensitive-content, and status validation."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import jsonschema

from services.provenance_service import verify_source_evidence_integrity

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "annotation.schema.json"
PII_PATTERNS = [
    ("INDONESIAN_NIK", re.compile(r"\b\d{16}\b")),
    ("EMAIL_ADDRESS", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("PHONE_NUMBER", re.compile(r"\b(?:\+62|08)\d{8,12}\b")),
]


def load_annotation_schema() -> dict[str, Any]:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def scan_sensitive_content(text: str) -> list[str]:
    findings: list[str] = []
    for label, pat in PII_PATTERNS:
        if pat.search(text):
            findings.append(label)
    return findings


def validate_annotation(
    record: dict[str, Any],
    *,
    full_document_text: str | None = None,
    total_pages: int | None = None,
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    schema = load_annotation_schema()

    try:
        jsonschema.validate(instance=record, schema=schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"Schema validation error: {exc.message}")

    # Enforce AI/rule non-self-approval
    if record.get("origin") in ("AI_SUGGESTED", "RULE_BASED_EXTRACTED") and record.get("review_status") in (
        "VERIFIED",
        "VERIFIED_WITH_CORRECTIONS",
    ):
        errors.append(
            f"AI/rule origin '{record.get('origin')}' cannot hold verified status '{record.get('review_status')}' without human review."
        )

    # Enforce fact vs allegation separation
    if record.get("annotation_type") == "COURT_FINDING":
        desc = str(record.get("content", {}).get("description", "")).lower()
        if "alleged by" in desc or "party allegation" in desc:
            errors.append("Semantic conflation: COURT_FINDING cannot describe an unverified party allegation.")

    # Validate source_evidence integrity
    for ev in record.get("source_evidence", []):
        ok, ev_errors = verify_source_evidence_integrity(
            ev, full_document_text=full_document_text, total_pages=total_pages
        )
        if not ok:
            errors.extend(ev_errors)

    # Sensitive PII check in content description
    content_desc = str(record.get("content", {}).get("description", ""))
    pii_hits = scan_sensitive_content(content_desc)
    if pii_hits and record.get("classification") == "PUBLIC":
        errors.append(f"Sensitive PII detected in PUBLIC annotation: {pii_hits}")

    return (len(errors) == 0, errors)
