"""Senior adjudication workflow for escalated annotation discrepancies."""

from __future__ import annotations

import copy
import uuid
from typing import Any

from database.models import AnnotationDatabase, utc_now_iso
from services.version_service import VersionService


class AdjudicationService:
    """Resolves escalated disagreements with immutable version and audit trails."""

    def __init__(
        self,
        db: AnnotationDatabase | None = None,
        version_service: VersionService | None = None,
    ) -> None:
        self.db = db
        self.version_service = version_service or VersionService(db)

    def adjudicate(
        self,
        *,
        discrepancy: dict[str, Any],
        annotation: dict[str, Any],
        adjudicator_id: str,
        resolved_status: str,
        final_semantic_category: str,
        adjudication_rationale: str,
    ) -> dict[str, Any]:
        if resolved_status not in ("VERIFIED", "VERIFIED_WITH_CORRECTIONS", "REJECTED"):
            raise ValueError(f"Invalid adjudicated resolved_status: {resolved_status}")

        prev = copy.deepcopy(annotation)
        updated = copy.deepcopy(annotation)
        updated["annotation_type"] = final_semantic_category
        updated["semantic_category"] = final_semantic_category
        updated["review_status"] = resolved_status
        updated["origin"] = "HUMAN_VERIFIED" if resolved_status == "VERIFIED" else "HUMAN_CORRECTED"
        updated["annotation_version"] = int(updated.get("annotation_version", 1)) + 1

        adj_rec = {
            "adjudication_id": f"ADJ-{uuid.uuid4().hex[:10].upper()}",
            "discrepancy_id": discrepancy["discrepancy_id"],
            "annotation_id": annotation["annotation_id"],
            "adjudicator_id": adjudicator_id,
            "resolved_status": resolved_status,
            "final_semantic_category": final_semantic_category,
            "adjudication_rationale": adjudication_rationale,
            "adjudicated_at": utc_now_iso(),
        }
        discrepancy["status"] = "RESOLVED"

        self.version_service.record_version(
            updated["annotation_id"],
            previous_payload=prev,
            new_payload=updated,
            changed_by=adjudicator_id,
            change_reason=f"Adjudication ({adj_rec['adjudication_id']}): {adjudication_rationale}",
        )

        if self.db is not None:
            self.db.save_annotation(updated, actor_id=adjudicator_id)
            with self.db.connection() as conn:
                conn.execute(
                    "UPDATE discrepancies SET status = 'RESOLVED' WHERE discrepancy_id = ?",
                    (discrepancy["discrepancy_id"],),
                )
                conn.execute(
                    """
                    INSERT INTO adjudication_records
                    (adjudication_id, discrepancy_id, annotation_id, adjudicator_id,
                     resolved_status, final_semantic_category, adjudication_rationale, adjudicated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        adj_rec["adjudication_id"],
                        adj_rec["discrepancy_id"],
                        adj_rec["annotation_id"],
                        adjudicator_id,
                        resolved_status,
                        final_semantic_category,
                        adjudication_rationale,
                        adj_rec["adjudicated_at"],
                    ),
                )
            self.db.log_audit(
                "ADJUDICATION",
                adj_rec["adjudication_id"],
                "RESOLVE_DISCREPANCY",
                adjudicator_id,
                "HUMAN",
                {"discrepancy_id": discrepancy["discrepancy_id"], "resolved_status": resolved_status},
            )

        return {"adjudication_record": adj_rec, "annotation": updated, "discrepancy": discrepancy}
