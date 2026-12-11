"""Human verification workflow service.

Never overwrites machine-extracted values when a reviewer corrects a field.
Stores both machine_value and verified_value plus full review history.
"""

import datetime as dt
import json
import sqlite3
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from services.provenance_service import write_audit_log

VALID_TRANSITIONS = {
    "EXTRACTED": {"SCHEMA_VALIDATED", "NEEDS_CORRECTION", "INCOMPLETE", "REJECTED"},
    "SCHEMA_VALIDATED": {"QUALITY_CHECKED", "NEEDS_CORRECTION", "INCOMPLETE", "REJECTED"},
    "QUALITY_CHECKED": {"PENDING_HUMAN_REVIEW", "NEEDS_CORRECTION", "INCOMPLETE"},
    "PENDING_HUMAN_REVIEW": {"VERIFIED", "NEEDS_CORRECTION", "INCOMPLETE", "DISPUTED", "REJECTED"},
    "VERIFIED": {"APPROVED_FOR_DOWNSTREAM_USE", "DISPUTED", "WITHDRAWN"},
    "APPROVED_FOR_DOWNSTREAM_USE": {"WITHDRAWN", "DISPUTED"},
    "NEEDS_CORRECTION": {"PENDING_HUMAN_REVIEW", "SCHEMA_VALIDATED", "REJECTED"},
    "INCOMPLETE": {"PENDING_HUMAN_REVIEW", "REJECTED"},
    "DISPUTED": {"PENDING_HUMAN_REVIEW", "VERIFIED", "REJECTED"},
    "REJECTED": set(),
    "WITHDRAWN": set(),
}


@dataclass
class FieldReviewAction:
    field_name: str
    action: str  # CONFIRM, CORRECT, MARK_UNAVAILABLE, FLAG_CONFLICT
    reviewer_value: Any = None
    evidence: Optional[str] = None
    note: Optional[str] = None


class ReviewService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def advance_workflow_status(
        self,
        metadata_id: str,
        new_status: str,
        actor: str,
        reviewer_role: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> None:
        row = self.conn.execute(
            "SELECT human_review_status, raw_record_json FROM judgment_metadata WHERE metadata_id = ?",
            (metadata_id,),
        ).fetchone()
        if not row:
            raise KeyError(f"Metadata record not found: {metadata_id}")

        current = row["human_review_status"]
        allowed = VALID_TRANSITIONS.get(current, set())
        if new_status not in allowed:
            raise ValueError(f"Invalid workflow transition from '{current}' to '{new_status}'")

        if new_status in ("VERIFIED", "APPROVED_FOR_DOWNSTREAM_USE") and not reviewer_role:
            raise ValueError(f"Transition to '{new_status}' requires an explicit human reviewer_role")

        now = dt.datetime.now(dt.timezone.utc).isoformat()
        record = json.loads(row["raw_record_json"])
        record["quality_and_verification"]["human_review_status"] = new_status
        if reviewer_role:
            record["quality_and_verification"]["reviewer_role"] = reviewer_role
            record["quality_and_verification"]["review_timestamp"] = now
        if notes:
            record["quality_and_verification"]["discrepancy_notes"] = notes

        with self.conn:
            self.conn.execute(
                """
                UPDATE judgment_metadata
                SET human_review_status = ?, reviewer_role = COALESCE(?, reviewer_role),
                    review_timestamp = CASE WHEN ? IS NOT NULL THEN ? ELSE review_timestamp END,
                    raw_record_json = ?, updated_at = ?
                WHERE metadata_id = ?
                """,
                (new_status, reviewer_role, reviewer_role, now, json.dumps(record, ensure_ascii=False), now, metadata_id),
            )
            write_audit_log(
                self.conn,
                entity_type="judgment_metadata",
                entity_id=metadata_id,
                action=f"STATUS_TRANSITION:{current}->{new_status}",
                actor=actor,
                details=notes,
            )

    def submit_human_review(
        self,
        metadata_id: str,
        reviewer_role: str,
        new_status: str,
        field_actions: List[FieldReviewAction],
        review_notes: Optional[str] = None,
        reviewer_id: Optional[str] = None,
    ) -> str:
        """
        Apply human review actions while preserving machine-extracted values.
        """
        row = self.conn.execute(
            "SELECT human_review_status, raw_record_json FROM judgment_metadata WHERE metadata_id = ?",
            (metadata_id,),
        ).fetchone()
        if not row:
            raise KeyError(f"Metadata record not found: {metadata_id}")

        current = row["human_review_status"]
        if new_status not in VALID_TRANSITIONS.get(current, set()):
            raise ValueError(f"Invalid review transition from '{current}' to '{new_status}'")

        now = dt.datetime.now(dt.timezone.utc).isoformat()
        review_id = f"REV-{uuid.uuid4().hex[:12].upper()}"
        serialized_actions: List[Dict[str, Any]] = []

        with self.conn:
            for fa in field_actions:
                mf_row = self.conn.execute(
                    "SELECT machine_value FROM metadata_fields WHERE metadata_id = ? AND field_name = ?",
                    (metadata_id, fa.field_name),
                ).fetchone()
                machine_val = json.loads(mf_row["machine_value"]) if mf_row and mf_row["machine_value"] is not None else None

                if fa.action == "CONFIRM":
                    ver_val = machine_val
                    v_status = "HUMAN_VERIFIED"
                    is_unavail = 0
                elif fa.action == "CORRECT":
                    ver_val = fa.reviewer_value
                    v_status = "HUMAN_VERIFIED"
                    is_unavail = 0
                elif fa.action == "MARK_UNAVAILABLE":
                    ver_val = None
                    v_status = "UNAVAILABLE"
                    is_unavail = 1
                elif fa.action == "FLAG_CONFLICT":
                    ver_val = fa.reviewer_value
                    v_status = "UNVERIFIED_MACHINE"
                    is_unavail = 0
                else:
                    raise ValueError(f"Unsupported review action: {fa.action}")

                # Never overwrite machine_value; only update verified_value
                self.conn.execute(
                    """
                    INSERT INTO metadata_fields (
                        metadata_id, field_name, machine_value, verified_value,
                        is_unavailable, verification_status, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(metadata_id, field_name) DO UPDATE SET
                        verified_value = excluded.verified_value,
                        is_unavailable = excluded.is_unavailable,
                        verification_status = excluded.verification_status,
                        updated_at = excluded.updated_at
                    """,
                    (
                        metadata_id,
                        fa.field_name,
                        json.dumps(machine_val, ensure_ascii=False),
                        json.dumps(ver_val, ensure_ascii=False),
                        is_unavail,
                        v_status,
                        now,
                    ),
                )

                serialized_actions.append({
                    "field_name": fa.field_name,
                    "action": fa.action,
                    "machine_value": machine_val,
                    "reviewer_value": ver_val,
                    "evidence": fa.evidence,
                    "note": fa.note,
                    "timestamp": now,
                })

            self.conn.execute(
                """
                INSERT INTO metadata_reviews (
                    review_id, metadata_id, reviewer_id, reviewer_role,
                    previous_status, new_status, review_notes, field_actions_json, reviewed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    review_id,
                    metadata_id,
                    reviewer_id,
                    reviewer_role,
                    current,
                    new_status,
                    review_notes,
                    json.dumps(serialized_actions, ensure_ascii=False),
                    now,
                ),
            )

            record = json.loads(row["raw_record_json"])
            record["quality_and_verification"]["human_review_status"] = new_status
            record["quality_and_verification"]["reviewer_role"] = reviewer_role
            record["quality_and_verification"]["review_timestamp"] = now
            if review_notes:
                record["quality_and_verification"]["discrepancy_notes"] = review_notes

            # Bump version snapshot
            max_ver = self.conn.execute(
                "SELECT COALESCE(MAX(version_number), 0) AS mv FROM metadata_versions WHERE metadata_id = ?",
                (metadata_id,),
            ).fetchone()["mv"]
            self.conn.execute(
                """
                INSERT INTO metadata_versions (metadata_id, version_number, snapshot_json, change_reason, changed_by, changed_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (metadata_id, max_ver + 1, json.dumps(record, ensure_ascii=False), f"Human review {review_id}", reviewer_role, now),
            )

            self.conn.execute(
                """
                UPDATE judgment_metadata
                SET human_review_status = ?, reviewer_role = ?, review_timestamp = ?,
                    raw_record_json = ?, updated_at = ?
                WHERE metadata_id = ?
                """,
                (new_status, reviewer_role, now, json.dumps(record, ensure_ascii=False), now, metadata_id),
            )

            write_audit_log(
                self.conn,
                entity_type="metadata_review",
                entity_id=review_id,
                action=f"HUMAN_REVIEW:{current}->{new_status}",
                actor=reviewer_role,
                details=f"Reviewed {len(field_actions)} fields on {metadata_id}",
            )

        return review_id
