"""Human-in-the-loop review workflow with immutable audit history."""

from __future__ import annotations

import json
import uuid
from typing import Any, Dict, List, Optional

from src.database import ClassificationDatabase
from src.models import ConfidenceType, ReviewDecisionAction, ReviewStatus, utc_now_iso


ACTION_TO_STATUS = {
    ReviewDecisionAction.ACCEPT.value: ReviewStatus.VERIFIED.value,
    ReviewDecisionAction.CORRECT.value: ReviewStatus.VERIFIED_WITH_CORRECTIONS.value,
    ReviewDecisionAction.REJECT.value: ReviewStatus.REJECTED.value,
    ReviewDecisionAction.DISPUTE.value: ReviewStatus.DISPUTED.value,
    ReviewDecisionAction.REQUEST_SOURCE_REVIEW.value: ReviewStatus.NEEDS_SOURCE_REVIEW.value,
    ReviewDecisionAction.REQUEST_TAXONOMY_REVIEW.value: ReviewStatus.NEEDS_TAXONOMY_REVIEW.value,
}


class ReviewManager:
    """Manages human review queue, decisions, corrections, and immutable audit logging."""

    def __init__(self, db: ClassificationDatabase) -> None:
        self.db = db

    def get_pending_queue(self) -> List[Dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM classification_records
                WHERE review_status IN ('PENDING_HUMAN_REVIEW', 'NEEDS_SOURCE_REVIEW', 'NEEDS_TAXONOMY_REVIEW', 'DISPUTED')
                ORDER BY created_at ASC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def submit_decision(
        self,
        classification_id: str,
        reviewer_id: str,
        decision: str,
        rationale: str,
        corrected_taxonomy_concept_id: Optional[str] = None,
        corrected_label: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not reviewer_id or not reviewer_id.strip():
            raise ValueError("reviewer_id is required; never invent or omit reviewer identity.")
        if decision not in ACTION_TO_STATUS:
            raise ValueError(f"Unsupported review decision: {decision}")
        if decision in (
            ReviewDecisionAction.CORRECT.value,
            ReviewDecisionAction.REJECT.value,
            ReviewDecisionAction.DISPUTE.value,
        ) and not rationale.strip():
            raise ValueError(f"A non-empty rationale is required for decision '{decision}'.")
        if decision == ReviewDecisionAction.CORRECT.value and not (
            corrected_taxonomy_concept_id and corrected_label
        ):
            raise ValueError("CORRECT decision requires corrected_taxonomy_concept_id and corrected_label.")

        resulting_status = ACTION_TO_STATUS[decision]
        now = utc_now_iso()
        review_id = f"REV-{uuid.uuid4().hex[:10].upper()}"

        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM classification_records WHERE classification_id = ?",
                (classification_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Classification record not found: {classification_id}")
            current = dict(row)

            # Bump patch version without overwriting previous classification_versions snapshot
            parts = current["classification_version"].split(".")
            new_version = f"{parts[0]}.{parts[1]}.{int(parts[2]) + 1}"

            new_concept_id = corrected_taxonomy_concept_id or current["taxonomy_concept_id"]
            new_label = corrected_label or current["predicted_label"]
            new_conf_type = (
                ConfidenceType.HUMAN_VERIFIED.value
                if resulting_status in (ReviewStatus.VERIFIED.value, ReviewStatus.VERIFIED_WITH_CORRECTIONS.value)
                else current["confidence_type"]
            )

            conn.execute(
                """
                UPDATE classification_records
                SET classification_version=?, taxonomy_concept_id=?, predicted_label=?,
                    confidence_type=?, review_status=?, review_decision=?,
                    reviewer_rationale=?, updated_at=?
                WHERE classification_id=?
                """,
                (
                    new_version,
                    new_concept_id,
                    new_label,
                    new_conf_type,
                    resulting_status,
                    decision,
                    rationale,
                    now,
                    classification_id,
                ),
            )

            conn.execute(
                """
                INSERT INTO review_decisions (
                    review_id, classification_id, reviewer_id, decision,
                    resulting_status, corrected_taxonomy_concept_id, corrected_label,
                    rationale, decided_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    review_id,
                    classification_id,
                    reviewer_id.strip(),
                    decision,
                    resulting_status,
                    corrected_taxonomy_concept_id,
                    corrected_label,
                    rationale,
                    now,
                ),
            )

            snapshot = dict(current)
            snapshot.update(
                {
                    "classification_version": new_version,
                    "taxonomy_concept_id": new_concept_id,
                    "predicted_label": new_label,
                    "confidence_type": new_conf_type,
                    "review_status": resulting_status,
                    "review_decision": decision,
                    "reviewer_rationale": rationale,
                    "updated_at": now,
                }
            )
            conn.execute(
                """
                INSERT INTO classification_versions (
                    classification_id, classification_version, taxonomy_concept_id,
                    predicted_label, review_status, snapshot_json, recorded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    classification_id,
                    new_version,
                    new_concept_id,
                    new_label,
                    resulting_status,
                    json.dumps(snapshot, ensure_ascii=False),
                    now,
                ),
            )

            conn.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, actor_id, details_json, logged_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    "review_decision",
                    classification_id,
                    decision,
                    reviewer_id.strip(),
                    json.dumps(
                        {
                            "review_id": review_id,
                            "resulting_status": resulting_status,
                            "corrected_concept": corrected_taxonomy_concept_id,
                            "rationale": rationale,
                        },
                        ensure_ascii=False,
                    ),
                    now,
                ),
            )
            conn.commit()

        return {
            "review_id": review_id,
            "classification_id": classification_id,
            "decision": decision,
            "resulting_status": resulting_status,
            "new_version": new_version,
        }
