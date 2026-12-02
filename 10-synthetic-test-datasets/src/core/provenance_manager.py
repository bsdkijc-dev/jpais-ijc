"""ProvenanceManager managing SQLite control plane and release lifecycle gates."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any, Dict, List
import uuid

VALID_LIFECYCLE_STATES = [
    "GENERATED",
    "SCHEMA_VALIDATED",
    "QUALITY_VALIDATED",
    "PROVENANCE_VALIDATED",
    "PRIVACY_REVIEWED",
    "HUMAN_REVIEWED",
    "APPROVED_FOR_RELEASE",
    "PUBLISHED",
]


class ProvenanceManager:
    """Initializes SQLite control plane, logs runs/hashes, and enforces release gates."""

    def __init__(self, db_path: Path, schema_sql_path: Path) -> None:
        self.db_path = Path(db_path)
        self.schema_sql_path = Path(schema_sql_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        ddl = self.schema_sql_path.read_text(encoding="utf-8")
        with self.connect() as conn:
            conn.executescript(ddl)

    @staticmethod
    def utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def sha256_obj(obj: Any) -> str:
        raw = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def start_run(
        self,
        run_id: str,
        generator_version: str,
        schema_version: str,
        profile_name: str,
        random_seed: int,
        config: Dict[str, Any],
    ) -> None:
        now = self.utc_now()
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO generation_runs
                (run_id, generator_version, schema_version, profile_name, random_seed, config_json, started_at_utc, lifecycle_state)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'GENERATED')
                """,
                (run_id, generator_version, schema_version, profile_name, random_seed, json.dumps(config), now),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO human_approvals
                (approval_id, run_id, approver, decision, target_destination, decided_at_utc, rationale)
                VALUES (?, ?, 'UNASSIGNED', 'PENDING', 'LOCAL_ONLY', ?, 'Default private local asset')
                """,
                (f"APR-{run_id}", run_id, now),
            )
            conn.execute(
                "INSERT INTO audit_logs (log_id, run_id, actor, action, details_json, logged_at_utc) VALUES (?, ?, 'micro_agent_011', 'START_RUN', ?, ?)",
                (f"LOG-{run_id}-START-{uuid.uuid4().hex[:8]}", run_id, json.dumps({"profile": profile_name, "seed": random_seed}), now),
            )

    def complete_run(self, run_id: str, record_count: int, manifest: Dict[str, Any], file_hashes: List[Dict[str, Any]]) -> None:
        now = self.utc_now()
        with self.connect() as conn:
            conn.execute(
                "UPDATE generation_runs SET completed_at_utc = ?, record_count = ? WHERE run_id = ?",
                (now, record_count, run_id),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO dataset_manifests
                (manifest_id, run_id, classification, lifecycle_state, manifest_json, created_at_utc, updated_at_utc)
                VALUES (?, ?, 'S0_SYNTHETIC', 'GENERATED', ?, ?, ?)
                """,
                (manifest["manifest_id"], run_id, json.dumps(manifest), now, now),
            )
            for idx, fh in enumerate(file_hashes):
                conn.execute(
                    """
                    INSERT OR REPLACE INTO dataset_hashes
                    (hash_id, run_id, file_path, sha256_hex, byte_size, record_count, computed_at_utc)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (f"HASH-{run_id}-{idx:03d}", run_id, fh["path"], fh["sha256"], fh["bytes"], fh["records"], now),
                )

    def transition_state(self, run_id: str, new_state: str, actor: str = "micro_agent_011") -> None:
        if new_state not in VALID_LIFECYCLE_STATES:
            raise ValueError(f"Invalid lifecycle state: {new_state}")
        now = self.utc_now()
        with self.connect() as conn:
            conn.execute("UPDATE generation_runs SET lifecycle_state = ? WHERE run_id = ?", (new_state, run_id))
            conn.execute(
                "UPDATE dataset_manifests SET lifecycle_state = ?, updated_at_utc = ? WHERE run_id = ?",
                (new_state, now, run_id),
            )
            conn.execute(
                "INSERT INTO audit_logs (log_id, run_id, actor, action, details_json, logged_at_utc) VALUES (?, ?, ?, 'STATE_TRANSITION', ?, ?)",
                (f"LOG-{run_id}-{new_state}-{uuid.uuid4().hex[:8]}", run_id, actor, json.dumps({"new_state": new_state}), now),
            )

    def can_release_externally(self, run_id: str) -> tuple[bool, str]:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT decision, target_destination FROM human_approvals WHERE run_id = ? ORDER BY decided_at_utc DESC LIMIT 1",
                (run_id,),
            ).fetchone()
            if not row:
                return False, "No human_approvals record found."
            if row["decision"] != "APPROVED":
                return False, f"Release blocked: human_approvals.decision == '{row['decision']}' (requires 'APPROVED')."
            hashes = conn.execute("SELECT file_path, sha256_hex FROM dataset_hashes WHERE run_id = ?", (run_id,)).fetchall()
            if not hashes:
                return False, "Release blocked: no SHA-256 hashes recorded."
        return True, "Approved for external release."
