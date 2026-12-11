"""Temporal consistency validator for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

import sqlite3
from datetime import date
from typing import List, Optional

from .models import ValidationIssue


def _parse_date(val: Optional[str]) -> Optional[date]:
    if not val:
        return None
    try:
        return date.fromisoformat(val[:10])
    except ValueError:
        return None


def validate_temporal(conn: sqlite3.Connection) -> List[ValidationIssue]:
    issues: List[ValidationIssue] = []

    concepts = conn.execute(
        "SELECT concept_id, valid_from, valid_until, status FROM concepts"
    ).fetchall()

    for c in concepts:
        cid = c["concept_id"]
        vf_raw = c["valid_from"]
        vu_raw = c["valid_until"]
        vf = _parse_date(vf_raw)
        vu = _parse_date(vu_raw)

        if vf_raw and vf is None:
            issues.append(ValidationIssue(
                severity="ERROR", validator="temporal_validator", code="INVALID_VALID_FROM_DATE",
                concept_id=cid, message=f"Invalid valid_from date '{vf_raw}'."
            ))
        if vu_raw and vu is None:
            issues.append(ValidationIssue(
                severity="ERROR", validator="temporal_validator", code="INVALID_VALID_UNTIL_DATE",
                concept_id=cid, message=f"Invalid valid_until date '{vu_raw}'."
            ))
        if vf and vu and vf > vu:
            issues.append(ValidationIssue(
                severity="ERROR", validator="temporal_validator", code="INVALID_TEMPORAL_INTERVAL",
                concept_id=cid, message=f"valid_from ({vf_raw}) is after valid_until ({vu_raw})."
            ))

    # Check if any deprecated/superseded concept is used as an active label or active mapping target
    dep_rows = conn.execute(
        """
        SELECT tm.legacy_record_id, tm.proposed_concept_id, c.status
        FROM taxonomy_mappings tm
        JOIN concepts c ON tm.proposed_concept_id = c.concept_id
        WHERE c.status IN ('DEPRECATED', 'SUPERSEDED', 'WITHDRAWN')
          AND tm.review_status = 'APPROVED'
        """
    ).fetchall()
    for dr in dep_rows:
        issues.append(ValidationIssue(
            severity="ERROR", validator="temporal_validator", code="DEPRECATED_CONCEPT_IN_ACTIVE_MAPPING",
            concept_id=dr["proposed_concept_id"],
            message=f"Approved mapping '{dr['legacy_record_id']}' points to '{dr['status']}' concept '{dr['proposed_concept_id']}'."
        ))

    return issues
