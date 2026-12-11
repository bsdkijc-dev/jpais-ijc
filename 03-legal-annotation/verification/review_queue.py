"""Human review queue and reviewer assignment management."""

from __future__ import annotations

import uuid
from typing import Any

from database.models import AnnotationDatabase, utc_now_iso

VALID_REVIEWER_ROLES = {"LEGAL_ANNOTATOR", "SENIOR_REVIEWER", "ADJUDICATOR", "DOMAIN_EXPERT"}
VALID_MODES = {"INDEPENDENT_ANNOTATION", "AI_VERIFICATION_CHECK"}


class ReviewQueue:
    """Routes candidate and escalated annotations to qualified human reviewers."""

    def __init__(self, db: AnnotationDatabase | None = None) -> None:
        self.db = db
        self.assignments: list[dict[str, Any]] = []

    def assign_reviewer(
        self,
        *,
        annotation_id: str,
        reviewer_id: str,
        reviewer_role: str = "LEGAL_ANNOTATOR",
        assignment_mode: str = "AI_VERIFICATION_CHECK",
    ) -> dict[str, Any]:
        if reviewer_role not in VALID_REVIEWER_ROLES:
            raise ValueError(f"Invalid reviewer_role: {reviewer_role}")
        if assignment_mode not in VALID_MODES:
            raise ValueError(f"Invalid assignment_mode: {assignment_mode}")
        if reviewer_id.startswith("AI_") or reviewer_id in ("SYSTEM", "ANNOTATION_ENGINE_V1"):
            raise PermissionError("Automated/AI processes cannot be assigned as human reviewers.")

        assignment = {
            "assignment_id": f"ASG-{uuid.uuid4().hex[:10].upper()}",
            "annotation_id": annotation_id,
            "reviewer_id": reviewer_id,
            "reviewer_role": reviewer_role,
            "assignment_mode": assignment_mode,
            "assigned_at": utc_now_iso(),
            "status": "ASSIGNED",
        }
        self.assignments.append(assignment)

        if self.db is not None:
            with self.db.connection() as conn:
                conn.execute(
                    """
                    INSERT INTO reviewer_assignments
                    (assignment_id, annotation_id, reviewer_id, reviewer_role, assignment_mode, assigned_at, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        assignment["assignment_id"],
                        annotation_id,
                        reviewer_id,
                        reviewer_role,
                        assignment_mode,
                        assignment["assigned_at"],
                        "ASSIGNED",
                    ),
                )
            self.db.log_audit(
                "REVIEWER_ASSIGNMENT",
                assignment["assignment_id"],
                "ASSIGN_REVIEWER",
                reviewer_id,
                "HUMAN",
                {"annotation_id": annotation_id, "mode": assignment_mode},
            )
        return assignment

    def build_queue(self, annotations: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Prioritize low-confidence (<0.60) and disputed items first."""
        pending = [
            a
            for a in annotations
            if a.get("review_status") in ("PENDING_HUMAN_REVIEW", "DISPUTED", "INCOMPLETE", "DRAFT")
        ]
        return sorted(
            pending,
            key=lambda a: (
                0 if a.get("review_status") == "DISPUTED" else 1,
                0 if float(a.get("confidence", 1.0)) < 0.60 else 1,
                float(a.get("confidence", 1.0)),
            ),
        )
