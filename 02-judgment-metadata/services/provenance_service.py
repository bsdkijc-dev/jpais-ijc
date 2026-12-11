"""Field-level provenance and audit logging service."""

import datetime as dt
import sqlite3
from typing import Any, Dict, Optional


def build_field_provenance(
    field_name: str,
    value: Any,
    source_document_id: str,
    extraction_method: str,
    confidence: float,
    confidence_reason: str,
    verification_status: str = "UNVERIFIED_MACHINE",
    page: Optional[int] = None,
    section: Optional[str] = None,
    sheet: Optional[str] = None,
    row: Optional[int] = None,
) -> Dict[str, Any]:
    loc: Dict[str, Any] = {}
    if page is not None:
        loc["page"] = page
    if section is not None:
        loc["section"] = section
    if sheet is not None:
        loc["sheet"] = sheet
    if row is not None:
        loc["row"] = row

    return {
        "field_name": field_name,
        "value": value,
        "source_document_id": source_document_id,
        "source_location": loc if loc else None,
        "extraction_method": extraction_method,
        "confidence": confidence,
        "confidence_reason": confidence_reason,
        "verification_status": verification_status,
    }


def write_audit_log(
    conn: sqlite3.Connection,
    entity_type: str,
    entity_id: str,
    action: str,
    actor: str,
    details: Optional[str] = None,
) -> None:
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    conn.execute(
        """
        INSERT INTO audit_logs (entity_type, entity_id, action, actor, details, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (entity_type, entity_id, action, actor, details, now),
    )
