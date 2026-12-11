"""Discrepancy logging and escalation management."""

from __future__ import annotations

import uuid
from typing import Any

from database.models import AnnotationDatabase, utc_now_iso


class DiscrepancyManager:
    """Tracks inter-annotator and candidate-vs-reviewer discrepancies."""

    def __init__(self, db: AnnotationDatabase | None = None) -> None:
        self.db = db
        self.discrepancies: list[dict[str, Any]] = []

    def report_discrepancy(
        self,
        *,
        annotation_id: str,
        discrepancy_type: str,
        reported_by: str,
        reviewer_a_label: str,
        reviewer_b_label: str,
        severity: str = "HIGH",
    ) -> dict[str, Any]:
        rec = {
            "discrepancy_id": f"DISC-{uuid.uuid4().hex[:10].upper()}",
            "annotation_id": annotation_id,
            "discrepancy_type": discrepancy_type,
            "reported_by": reported_by,
            "reviewer_a_label": reviewer_a_label,
            "reviewer_b_label": reviewer_b_label,
            "severity": severity,
            "status": "ESCALATED" if severity in ("HIGH", "CRITICAL") else "OPEN",
            "created_at": utc_now_iso(),
        }
        self.discrepancies.append(rec)

        if self.db is not None:
            with self.db.connection() as conn:
                conn.execute(
                    """
                    INSERT INTO discrepancies
                    (discrepancy_id, annotation_id, discrepancy_type, reported_by,
                     reviewer_a_label, reviewer_b_label, severity, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        rec["discrepancy_id"],
                        annotation_id,
                        discrepancy_type,
                        reported_by,
                        reviewer_a_label,
                        reviewer_b_label,
                        severity,
                        rec["status"],
                        rec["created_at"],
                    ),
                )
            self.db.log_audit(
                "DISCREPANCY",
                rec["discrepancy_id"],
                "REPORT_DISCREPANCY",
                reported_by,
                "HUMAN",
                {"annotation_id": annotation_id, "severity": severity},
            )
        return rec
