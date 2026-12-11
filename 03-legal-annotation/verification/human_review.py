"""Human review decision processor preserving candidate outputs, versions, and audit trails."""

from __future__ import annotations

import copy
import json
import uuid
from typing import Any

from database.models import AnnotationDatabase, utc_now_iso
from services.version_service import VersionService


ACTION_TO_STATUS = {
    "CONFIRM": "VERIFIED",
    "CORRECT": "VERIFIED_WITH_CORRECTIONS",
    "REJECT": "REJECTED",
    "MARK_SOURCE_INSUFFICIENT": "INCOMPLETE",
    "FLAG_AMBIGUITY": "DISPUTED",
    "ADD_MISSING_EVIDENCE": "PENDING_HUMAN_REVIEW",
    "REQUEST_SECOND_REVIEW": "PENDING_HUMAN_REVIEW",
    "ESCALATE_DISAGREEMENT": "DISPUTED",
}


class HumanReviewService:
    """Executes human review decisions and enforces non-self-approval."""

    def __init__(
        self,
        db: AnnotationDatabase | None = None,
        version_service: VersionService | None = None,
    ) -> None:
        self.db = db
        self.version_service = version_service or VersionService(db)

    def submit_review(
        self,
        annotation: dict[str, Any],
        *,
        reviewer_id: str,
        reviewer_role: str,
        decision_action: str,
        review_rationale: str,
        corrected_content: dict[str, Any] | None = None,
        additional_evidence: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        if reviewer_id.startswith("AI_") or reviewer_id in ("SYSTEM", "ANNOTATION_ENGINE_V1"):
            raise PermissionError("AI/automated process cannot approve or review its own annotations.")
        if decision_action not in ACTION_TO_STATUS:
            raise ValueError(f"Unsupported decision_action: {decision_action}")
        if not review_rationale or not review_rationale.strip():
            raise ValueError("review_rationale is mandatory for human review decisions.")

        previous_snapshot = copy.deepcopy(annotation)
        updated = copy.deepcopy(annotation)

        # Preserve original AI/rule candidate output before first human modification
        if updated.get("original_candidate_output") is None and updated.get("origin") in (
            "AI_SUGGESTED",
            "RULE_BASED_EXTRACTED",
        ):
            updated["original_candidate_output"] = {
                "origin": updated["origin"],
                "content": copy.deepcopy(updated["content"]),
                "annotation_type": updated["annotation_type"],
            }

        resulting_status = ACTION_TO_STATUS[decision_action]
        updated["review_status"] = resulting_status

        if decision_action == "CONFIRM":
            updated["origin"] = "HUMAN_VERIFIED"
        elif decision_action == "CORRECT":
            if not corrected_content:
                raise ValueError("corrected_content is required when decision_action is 'CORRECT'.")
            updated["content"] = {**updated["content"], **corrected_content}
            updated["origin"] = "HUMAN_CORRECTED"
        elif decision_action == "ADD_MISSING_EVIDENCE":
            if not additional_evidence:
                raise ValueError("additional_evidence is required for 'ADD_MISSING_EVIDENCE'.")
            updated["source_evidence"] = list(updated.get("source_evidence", [])) + additional_evidence

        review_record = {
            "review_id": f"REV-{uuid.uuid4().hex[:10].upper()}",
            "annotation_id": updated["annotation_id"],
            "reviewer_id": reviewer_id,
            "reviewer_role": reviewer_role,
            "decision_action": decision_action,
            "resulting_status": resulting_status,
            "review_rationale": review_rationale,
            "corrected_content": corrected_content,
            "reviewed_at": utc_now_iso(),
        }
        updated["reviewer_decision"] = review_record
        updated["annotation_version"] = int(updated.get("annotation_version", 1)) + 1

        self.version_service.record_version(
            updated["annotation_id"],
            previous_payload=previous_snapshot,
            new_payload=updated,
            changed_by=reviewer_id,
            change_reason=f"Human review ({decision_action}): {review_rationale}",
        )

        if self.db is not None:
            self.db.save_annotation(updated, actor_id=reviewer_id)
            with self.db.connection() as conn:
                conn.execute(
                    """
                    INSERT INTO reviewer_decisions
                    (review_id, annotation_id, reviewer_id, reviewer_role, decision_action,
                     resulting_status, review_rationale, corrected_content_json, reviewed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        review_record["review_id"],
                        review_record["annotation_id"],
                        reviewer_id,
                        reviewer_role,
                        decision_action,
                        resulting_status,
                        review_rationale,
                        json.dumps(corrected_content, ensure_ascii=False) if corrected_content else None,
                        review_record["reviewed_at"],
                    ),
                )
            self.db.log_audit(
                "REVIEWER_DECISION",
                review_record["review_id"],
                decision_action,
                reviewer_id,
                "HUMAN",
                {"annotation_id": updated["annotation_id"], "resulting_status": resulting_status},
            )

        return {"annotation": updated, "review_record": review_record}
