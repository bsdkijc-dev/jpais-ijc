"""Controlled corpus export service (CSV, JSON, JSONL, SQLite, DuckDB-compatible)."""

from __future__ import annotations

import csv
import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any

from processing.hash_documents import compute_sha256
from services.corpus_registry import log_audit, transaction, utc_now_iso

EXPORT_SCHEMA_VERSION = "1.0.0"
EXPORT_VERSION = "1.0.0"

ELIGIBLE_RELEASE_STATUSES = {"ELIGIBLE_FOR_METADATA_EXTRACTION", "APPROVED_FOR_RELEASE"}
RESTRICTED_CLASSIFICATIONS = {"RESTRICTED", "CONFIDENTIAL_QUARANTINE"}
BLOCKED_PRIVACY_STATUSES = {
    "NOT_SCREENED",
    "SCREENING_IN_PROGRESS",
    "FLAGGED_FOR_REVIEW",
    "HUMAN_REVIEW_REQUIRED",
    "REVIEWED_RESTRICTED",
    "REJECTED_FOR_RELEASE",
}

EXPORT_COLUMNS = [
    "corpus_document_id",
    "source_document_name",
    "source_id",
    "source_url",
    "original_filename",
    "file_size_bytes",
    "mime_type",
    "sha256",
    "imported_at",
    "import_method",
    "document_integrity_status",
    "processing_status",
    "classification",
    "privacy_review_status",
    "release_status",
    "court_name",
    "case_number",
    "judgment_date",
    "case_type",
    "current_version_number",
    "is_synthetic",
]


def fetch_exportable_records(
    conn: sqlite3.Connection,
    include_synthetic_only: bool = False,
) -> list[dict[str, Any]]:
    """Return only verified, privacy-cleared, non-restricted corpus records."""
    rows = conn.execute(
        """
        SELECT * FROM corpus_documents
        ORDER BY corpus_document_id ASC
        """
    ).fetchall()

    eligible: list[dict[str, Any]] = []
    for row in rows:
        if row["classification"] in RESTRICTED_CLASSIFICATIONS:
            continue
        if row["privacy_review_status"] in BLOCKED_PRIVACY_STATUSES:
            continue
        if row["release_status"] not in ELIGIBLE_RELEASE_STATUSES:
            continue
        if row["document_integrity_status"] != "VALID":
            continue
        if include_synthetic_only and int(row["is_synthetic"]) != 1:
            continue
        eligible.append({col: row[col] for col in EXPORT_COLUMNS})
    return eligible


def export_corpus(
    conn: sqlite3.Connection,
    output_dir: str | Path,
    approval_reference: str,
    classification: str = "S0_SYNTHETIC",
    include_synthetic_only: bool = False,
    actor_id: str = "export_service",
) -> dict[str, Any]:
    """Export eligible corpus metadata to CSV, JSON, JSONL, SQLite, and DuckDB-compatible SQL + manifest."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    records = fetch_exportable_records(conn, include_synthetic_only=include_synthetic_only)
    export_id = f"EXP-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    csv_path = out / f"{export_id}_corpus.csv"
    json_path = out / f"{export_id}_corpus.json"
    jsonl_path = out / f"{export_id}_corpus.jsonl"
    sqlite_path = out / f"{export_id}_corpus.db"
    duckdb_sql_path = out / f"{export_id}_duckdb_load.sql"
    manifest_path = out / f"{export_id}_manifest.json"

    # 1. CSV (UTF-8)
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=EXPORT_COLUMNS)
        writer.writeheader()
        for rec in records:
            writer.writerow(rec)

    # 2. JSON
    json_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

    # 3. JSONL
    with jsonl_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # 4. SQLite
    exp_conn = sqlite3.connect(str(sqlite_path))
    try:
        cols_ddl = ", ".join(
            f"{c} INTEGER" if c in {"file_size_bytes", "current_version_number", "is_synthetic"} else f"{c} TEXT"
            for c in EXPORT_COLUMNS
        )
        exp_conn.execute(f"CREATE TABLE IF NOT EXISTS exported_corpus ({cols_ddl});")
        placeholders = ", ".join("?" for _ in EXPORT_COLUMNS)
        for rec in records:
            exp_conn.execute(
                f"INSERT INTO exported_corpus VALUES ({placeholders});",
                [rec[c] for c in EXPORT_COLUMNS],
            )
        exp_conn.commit()
    finally:
        exp_conn.close()

    # 5. DuckDB-compatible SQL loader script
    duckdb_sql = (
        f"-- DuckDB-compatible table load for {export_id}\n"
        f"CREATE OR REPLACE TABLE corpus_export AS\n"
        f"SELECT * FROM read_csv_auto('{csv_path.name}', header=true);\n"
    )
    duckdb_sql_path.write_text(duckdb_sql, encoding="utf-8")

    # Source snapshot
    sources = conn.execute("SELECT source_id, source_name, collection_permission_status FROM sources ORDER BY source_id").fetchall()
    source_snapshot = [dict(s) for s in sources]

    file_hashes = {
        csv_path.name: compute_sha256(csv_path),
        json_path.name: compute_sha256(json_path),
        jsonl_path.name: compute_sha256(jsonl_path),
        sqlite_path.name: compute_sha256(sqlite_path),
        duckdb_sql_path.name: compute_sha256(duckdb_sql_path),
    }

    manifest = {
        "export_id": export_id,
        "export_timestamp": now,
        "export_version": EXPORT_VERSION,
        "record_count": len(records),
        "schema_version": EXPORT_SCHEMA_VERSION,
        "source_snapshot": source_snapshot,
        "file_hashes": file_hashes,
        "classification": classification,
        "approval_reference": approval_reference,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    with transaction(conn):
        log_audit(
            conn,
            actor_id=actor_id,
            action="CONTROLLED_EXPORT",
            entity_type="EXPORT",
            entity_id=export_id,
            previous_state=None,
            new_state={"record_count": len(records), "classification": classification},
            details=f"Exported {len(records)} records with manifest {manifest_path.name}",
        )

    return {
        "manifest": manifest,
        "manifest_path": str(manifest_path),
        "files": {
            "csv": str(csv_path),
            "json": str(json_path),
            "jsonl": str(jsonl_path),
            "sqlite": str(sqlite_path),
            "duckdb_sql": str(duckdb_sql_path),
        },
    }
