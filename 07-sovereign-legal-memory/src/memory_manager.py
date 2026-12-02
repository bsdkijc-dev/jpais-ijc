"""
SQLite + FTS5 Operational Legal Memory Manager.
Handles schema initialization, deterministic record ingestion, SHA-256 hashing,
non-destructive updates, audit logging, and controlled retention.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


SCHEMA_PATH = Path(__file__).resolve().parent.parent / "database" / "sqlite" / "schema.sql"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def compute_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class MemoryManager:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row

    @property
    def conn(self) -> sqlite3.Connection:
        return self._conn

    def close(self) -> None:
        self._conn.close()

    def initialise_schema(self) -> None:
        sql = SCHEMA_PATH.read_text(encoding="utf-8")
        self._conn.executescript(sql)
        self._conn.commit()

    def ingest_memory_record(self, record: Dict[str, Any], actor: str = "system") -> str:
        memory_id = record["memory_id"]
        now = utc_now_iso()
        provenance_json = json.dumps(record.get("provenance", []), ensure_ascii=False)
        metadata_json = json.dumps(record.get("metadata", {}), ensure_ascii=False)

        existing = self.get_memory_record(memory_id)
        action = "UPDATE" if existing else "CREATE"
        prev_ver = existing["memory_version"] if existing else None
        new_ver = record.get("memory_version", "1.0.0")

        self._conn.execute(
            """
            INSERT INTO memory_records (
                memory_id, memory_type, source_judgment_id, source_document_id,
                source_passage_id, taxonomy_concept_id, graph_entity_id,
                content_reference, summary, language, legal_domain, court_id,
                case_type, procedural_stage, decision_date, valid_from, valid_until,
                source_hash, source_status, verification_status, is_synthetic,
                synthetic_label, memory_version, created_at, updated_at,
                provenance_json, metadata_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(memory_id) DO UPDATE SET
                summary=excluded.summary,
                verification_status=excluded.verification_status,
                memory_version=excluded.memory_version,
                updated_at=excluded.updated_at,
                provenance_json=excluded.provenance_json,
                metadata_json=excluded.metadata_json
            """,
            (
                memory_id,
                record["memory_type"],
                record.get("source_judgment_id"),
                record["source_document_id"],
                record.get("source_passage_id"),
                record.get("taxonomy_concept_id"),
                record.get("graph_entity_id"),
                record["content_reference"],
                record["summary"],
                record.get("language", "id"),
                record.get("legal_domain"),
                record.get("court_id"),
                record.get("case_type"),
                record.get("procedural_stage"),
                record.get("decision_date"),
                record.get("valid_from"),
                record.get("valid_until"),
                record["source_hash"],
                record["source_status"],
                record["verification_status"],
                1 if record.get("is_synthetic", False) else 0,
                record.get("synthetic_label"),
                new_ver,
                record.get("created_at", now),
                now,
                provenance_json,
                metadata_json,
            ),
        )

        # Sync FTS5 index
        self._conn.execute("DELETE FROM memory_fts WHERE memory_id = ?", (memory_id,))
        self._conn.execute(
            """
            INSERT INTO memory_fts (memory_id, summary, legal_domain, court_id, case_type, content_reference)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                memory_id,
                record["summary"],
                record.get("legal_domain") or "",
                record.get("court_id") or "",
                record.get("case_type") or "",
                record["content_reference"],
            ),
        )

        self._conn.execute(
            """
            INSERT INTO memory_audit_log (memory_id, action, actor, reason, previous_version, new_version, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (memory_id, action, actor, "ingest_memory_record", prev_ver, new_ver, now),
        )
        self._conn.commit()
        return memory_id

    def archive_memory_record(self, memory_id: str, actor: str, reason: str) -> bool:
        """Controlled non-destructive retention: marks REJECTED/archived without erasing audit history."""
        existing = self.get_memory_record(memory_id)
        if not existing:
            return False
        now = utc_now_iso()
        self._conn.execute(
            "UPDATE memory_records SET verification_status = 'REJECTED', source_status = 'DEPRECATED', updated_at = ? WHERE memory_id = ?",
            (now, memory_id),
        )
        self._conn.execute("DELETE FROM memory_fts WHERE memory_id = ?", (memory_id,))
        self._conn.execute(
            """
            INSERT INTO memory_audit_log (memory_id, action, actor, reason, previous_version, new_version, created_at)
            VALUES (?, 'ARCHIVE', ?, ?, ?, ?, ?)
            """,
            (memory_id, actor, reason, existing["memory_version"], existing["memory_version"], now),
        )
        self._conn.commit()
        return True

    def rebuild_fts_index(self) -> int:
        self._conn.execute("DELETE FROM memory_fts")
        rows = self._conn.execute(
            "SELECT memory_id, summary, legal_domain, court_id, case_type, content_reference FROM memory_records WHERE verification_status != 'REJECTED'"
        ).fetchall()
        for r in rows:
            self._conn.execute(
                """
                INSERT INTO memory_fts (memory_id, summary, legal_domain, court_id, case_type, content_reference)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    r["memory_id"],
                    r["summary"],
                    r["legal_domain"] or "",
                    r["court_id"] or "",
                    r["case_type"] or "",
                    r["content_reference"],
                ),
            )
        self._conn.commit()
        return len(rows)

    def ingest_synthetic_bundle(self, bundle_path: str | Path) -> Dict[str, int]:
        bundle = json.loads(Path(bundle_path).read_text(encoding="utf-8"))
        for c in bundle.get("taxonomy_concepts", []):
            self._conn.execute(
                """
                INSERT OR REPLACE INTO taxonomy_concepts
                (concept_id, preferred_label_id, preferred_label_en, alt_labels_json, parent_concept_id,
                 definition, scope_note, version, valid_from, valid_until, approval_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    c["concept_id"],
                    c["preferred_label_id"],
                    c.get("preferred_label_en"),
                    json.dumps(c.get("alt_labels", []), ensure_ascii=False),
                    c.get("parent_concept_id"),
                    c["definition"],
                    c.get("scope_note"),
                    c["version"],
                    c.get("valid_from"),
                    c.get("valid_until"),
                    c["approval_status"],
                ),
            )
        for p in bundle.get("temporal_provisions", []):
            self._conn.execute(
                """
                INSERT OR REPLACE INTO temporal_provisions
                (provision_id, instrument_code, title, valid_from, valid_until, temporal_status,
                 predecessor_id, successor_id, transitional_note, source_document_id, source_hash,
                 verification_status, is_synthetic)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p["provision_id"],
                    p["instrument_code"],
                    p["title"],
                    p.get("valid_from"),
                    p.get("valid_until"),
                    p["temporal_status"],
                    p.get("predecessor_id"),
                    p.get("successor_id"),
                    p.get("transitional_note"),
                    p["source_document_id"],
                    p["source_hash"],
                    p["verification_status"],
                    1 if p.get("is_synthetic", True) else 0,
                ),
            )
        for n in bundle.get("graph_nodes", []):
            self._conn.execute(
                """
                INSERT OR REPLACE INTO graph_nodes
                (node_id, node_type, label, memory_id, properties_json, verification_status, is_synthetic)
                VALUES (?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    n["node_id"],
                    n["node_type"],
                    n["label"],
                    n.get("memory_id"),
                    json.dumps(n.get("properties", {}), ensure_ascii=False),
                    n["verification_status"],
                ),
            )
        for e in bundle.get("graph_edges", []):
            self._conn.execute(
                """
                INSERT OR REPLACE INTO graph_edges
                (edge_id, source_node_id, relationship_type, target_node_id, source_passage_id,
                 source_hash, verification_status, is_synthetic)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    e["edge_id"],
                    e["source_node_id"],
                    e["relationship_type"],
                    e["target_node_id"],
                    e.get("source_passage_id"),
                    e.get("source_hash"),
                    e["verification_status"],
                ),
            )
        self._conn.commit()
        count = 0
        for rec in bundle.get("memory_records", []):
            self.ingest_memory_record(rec, actor="synthetic_seed")
            count += 1
        return {
            "memory_records": count,
            "taxonomy_concepts": len(bundle.get("taxonomy_concepts", [])),
            "temporal_provisions": len(bundle.get("temporal_provisions", [])),
            "graph_nodes": len(bundle.get("graph_nodes", [])),
            "graph_edges": len(bundle.get("graph_edges", [])),
        }

    def get_memory_record(self, memory_id: str) -> Optional[Dict[str, Any]]:
        row = self._conn.execute("SELECT * FROM memory_records WHERE memory_id = ?", (memory_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["provenance"] = json.loads(d.pop("provenance_json", "[]"))
        d["metadata"] = json.loads(d.pop("metadata_json", "{}"))
        d["is_synthetic"] = bool(d["is_synthetic"])
        return d

    def list_memory_records(
        self,
        include_synthetic: bool = True,
        verification_statuses: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        query = "SELECT * FROM memory_records WHERE 1=1"
        params: List[Any] = []
        if not include_synthetic:
            query += " AND is_synthetic = 0"
        if verification_statuses:
            placeholders = ",".join("?" for _ in verification_statuses)
            query += f" AND verification_status IN ({placeholders})"
            params.extend(verification_statuses)
        rows = self._conn.execute(query, params).fetchall()
        results = []
        for row in rows:
            d = dict(row)
            d["provenance"] = json.loads(d.pop("provenance_json", "[]"))
            d["metadata"] = json.loads(d.pop("metadata_json", "{}"))
            d["is_synthetic"] = bool(d["is_synthetic"])
            results.append(d)
        return results

    def log_retrieval(
        self,
        retrieval_id: str,
        query_text: str,
        normalized_query: str,
        intent: str,
        channels_used: List[str],
        result_count: int,
        latency_ms: float,
        verification_summary: Dict[str, Any],
    ) -> None:
        self._conn.execute(
            """
            INSERT INTO retrieval_audit_log
            (retrieval_id, query_text, normalized_query, intent, channels_used,
             result_count, latency_ms, verification_summary, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                retrieval_id,
                query_text,
                normalized_query,
                intent,
                json.dumps(channels_used),
                result_count,
                latency_ms,
                json.dumps(verification_summary),
                utc_now_iso(),
            ),
        )
        self._conn.commit()
