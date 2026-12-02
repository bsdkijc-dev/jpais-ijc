"""Human approval workflow enforcement (no autonomous institutional or public release approval)."""

from __future__ import annotations

import re
import sqlite3

from src.core.exceptions import GovernanceViolationError, PrivacyGateError
from src.core.models import LifecycleStatus, utc_now_iso
from src.database.repository import log_audit, new_id
from src.governance.status import validate_lifecycle_status

REVIEWER_ID_RE = re.compile(r"^REV-[A-Z0-9_-]+$")
AUTO_ACTOR_PREFIXES = ("AI-", "AUTO-", "BOT-", "MODEL-")


def record_human_approval(
    conn: sqlite3.Connection,
    target_type: str,
    target_id: str,
    reviewer_id: str,
    decision_status: str,
    rationale: str,
) -> str:
    if any(reviewer_id.upper().startswith(p) for p in AUTO_ACTOR_PREFIXES):
        raise GovernanceViolationError(
            f"Autonomous or AI actors ({reviewer_id}) cannot issue human approval decisions."
        )
    if not REVIEWER_ID_RE.match(reviewer_id):
        raise GovernanceViolationError(
            f"Invalid reviewer_id format {reviewer_id!r}; expected pseudonymous internal ID 'REV-*'."
        )
    validated_status = validate_lifecycle_status(decision_status)
    if len(rationale.strip()) < 5:
        raise GovernanceViolationError("Human approval requires a substantive rationale (>= 5 characters).")

    if validated_status == LifecycleStatus.APPROVED_FOR_PUBLIC_RELEASE:
        row = conn.execute(
            """
            SELECT COUNT(*) AS cnt FROM privacy_assessments
            WHERE target_id = ? AND automated_flags_count > 0 AND human_review_status != 'VERIFIED'
            """,
            (target_id,),
        ).fetchone()
        if row and row["cnt"] > 0:
            raise PrivacyGateError(
                f"Cannot approve {target_id} for public release: unresolved privacy flags remain."
            )

    approval_id = new_id("APR")
    conn.execute(
        """
        INSERT INTO human_approvals
        (approval_id, target_type, target_id, reviewer_id, decision_status, rationale, decided_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (approval_id, target_type, target_id, reviewer_id, validated_status.value, rationale.strip(), utc_now_iso()),
    )
    log_audit(conn, reviewer_id, "HUMAN_APPROVAL", target_type, target_id, {"decision_status": validated_status.value})
    return approval_id
