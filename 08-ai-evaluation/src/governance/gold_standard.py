"""Gold-standard dataset isolation: prevents AI outputs from entering verified ground truth."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from src.core.exceptions import GovernanceViolationError
from src.core.models import SourceType, utc_now_iso
from src.database.repository import log_audit, new_id


ALLOWED_GOLD_SOURCE_TYPES = {
    SourceType.SYNTHETIC.value,
    SourceType.HUMAN_VERIFIED_PUBLIC.value,
    SourceType.APPROVED_INTERNAL.value,
}

ALLOWED_GOLD_REVIEWER_STATUSES = {
    "VERIFIED",
    "APPROVED_FOR_INTERNAL_USE",
    "APPROVED_FOR_PUBLIC_RELEASE",
}


def insert_gold_standard_label(
    conn: sqlite3.Connection,
    record_id: str,
    domain: str,
    label_payload: dict[str, Any],
    source_type: str,
    reviewer_status: str,
    verified_by_reviewer_id: str,
) -> str:
    if source_type == SourceType.AI_CANDIDATE.value:
        raise GovernanceViolationError(
            "AI_CANDIDATE outputs cannot be inserted into gold_standard_labels without independent human review."
        )
    if source_type not in ALLOWED_GOLD_SOURCE_TYPES:
        raise GovernanceViolationError(f"Disallowed gold-standard source_type: {source_type!r}")
    if reviewer_status not in ALLOWED_GOLD_REVIEWER_STATUSES:
        raise GovernanceViolationError(
            f"Gold-standard label requires human-verified reviewer_status, got: {reviewer_status!r}"
        )
    if not verified_by_reviewer_id.startswith("REV-"):
        raise GovernanceViolationError(
            f"Reviewer ID must be an approved pseudonymous identifier (REV-*), got: {verified_by_reviewer_id!r}"
        )

    label_id = new_id("GSL")
    conn.execute(
        """
        INSERT INTO gold_standard_labels
        (label_id, record_id, domain, label_payload_json, source_type, reviewer_status, verified_by_reviewer_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            label_id,
            record_id,
            domain,
            json.dumps(label_payload, sort_keys=True),
            source_type,
            reviewer_status,
            verified_by_reviewer_id,
            utc_now_iso(),
        ),
    )
    log_audit(conn, verified_by_reviewer_id, "INSERT_GOLD_LABEL", "GOLD_LABEL", label_id, {"record_id": record_id})
    return label_id
