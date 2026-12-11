"""Non-destructive annotation version history service."""

from __future__ import annotations

import copy
import json
import uuid
from typing import Any

from database.models import AnnotationDatabase, utc_now_iso


class VersionService:
    """Preserves immutable historical snapshots on every annotation update."""

    def __init__(self, db: AnnotationDatabase | None = None) -> None:
        self.db = db
        self._memory_versions: dict[str, list[dict[str, Any]]] = {}

    def record_version(
        self,
        annotation_id: str,
        previous_payload: dict[str, Any] | None,
        new_payload: dict[str, Any],
        changed_by: str,
        change_reason: str,
    ) -> dict[str, Any]:
        history = self._memory_versions.setdefault(annotation_id, [])
        next_version = (history[-1]["version_number"] + 1) if history else 1
        entry = {
            "version_id": f"VER-{uuid.uuid4().hex[:10].upper()}",
            "annotation_id": annotation_id,
            "version_number": next_version,
            "previous_payload": copy.deepcopy(previous_payload),
            "new_payload": copy.deepcopy(new_payload),
            "changed_by": changed_by,
            "change_reason": change_reason,
            "changed_at": utc_now_iso(),
        }
        history.append(entry)

        if self.db is not None:
            with self.db.connection() as conn:
                conn.execute(
                    """
                    INSERT INTO annotation_versions
                    (version_id, annotation_id, version_number, previous_payload_json, new_payload_json,
                     changed_by, change_reason, changed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        entry["version_id"],
                        annotation_id,
                        next_version,
                        json.dumps(previous_payload, ensure_ascii=False) if previous_payload else None,
                        json.dumps(new_payload, ensure_ascii=False),
                        changed_by,
                        change_reason,
                        entry["changed_at"],
                    ),
                )
            self.db.log_audit(
                "ANNOTATION_VERSION",
                entry["version_id"],
                "CREATE_VERSION",
                changed_by,
                "HUMAN" if "REV" in changed_by or "ADJ" in changed_by else "SYSTEM",
                {"annotation_id": annotation_id, "version_number": next_version, "reason": change_reason},
            )
        return entry

    def get_history(self, annotation_id: str) -> list[dict[str, Any]]:
        if self.db is not None:
            with self.db.connection() as conn:
                rows = conn.execute(
                    "SELECT * FROM annotation_versions WHERE annotation_id = ? ORDER BY version_number ASC",
                    (annotation_id,),
                ).fetchall()
            if rows:
                return [
                    {
                        "version_id": r["version_id"],
                        "annotation_id": r["annotation_id"],
                        "version_number": r["version_number"],
                        "previous_payload": json.loads(r["previous_payload_json"])
                        if r["previous_payload_json"]
                        else None,
                        "new_payload": json.loads(r["new_payload_json"]),
                        "changed_by": r["changed_by"],
                        "change_reason": r["change_reason"],
                        "changed_at": r["changed_at"],
                    }
                    for r in rows
                ]
        return list(self._memory_versions.get(annotation_id, []))
