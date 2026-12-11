"""Controlled metadata export service with classification enforcement."""

import csv
import datetime as dt
import hashlib
import json
import sqlite3
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import duckdb

EXPORT_MODES = {
    "internal_research",
    "approved_public",
    "synthetic_demo",
}


@dataclass
class ExportManifest:
    export_id: str
    export_timestamp: str
    export_mode: str
    schema_version: str
    source_snapshot: str
    record_count: int
    dataset_classification: str
    verification_status_filter: str
    provenance_references: List[str]
    file_hashes: Dict[str, str]
    approval_reference: Optional[str]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def filter_records_for_export(conn: sqlite3.Connection, export_mode: str) -> List[Dict[str, Any]]:
    """
    Strictly enforce export eligibility:
    - approved_public: ONLY PUBLIC + ELIGIBLE_PUBLIC + APPROVED_FOR_DOWNSTREAM_USE
    - synthetic_demo: ONLY SYNTHETIC_DEMO
    - internal_research: PUBLIC + INTERNAL + SYNTHETIC_DEMO (excludes RESTRICTED unless explicitly handled)
    """
    if export_mode not in EXPORT_MODES:
        raise ValueError(f"Unsupported export_mode '{export_mode}'. Must be one of {EXPORT_MODES}")

    rows = conn.execute("SELECT raw_record_json FROM judgment_metadata ORDER BY created_at").fetchall()
    records = [json.loads(r["raw_record_json"]) for r in rows]
    eligible: List[Dict[str, Any]] = []

    for rec in records:
        cls = rec.get("classification_and_access", {})
        qv = rec.get("quality_and_verification", {})
        data_cls = cls.get("data_classification")
        pub_elig = cls.get("publication_eligibility")
        rev_status = qv.get("human_review_status")

        if export_mode == "approved_public":
            if (
                data_cls == "PUBLIC"
                and pub_elig == "ELIGIBLE_PUBLIC"
                and rev_status == "APPROVED_FOR_DOWNSTREAM_USE"
            ):
                eligible.append(rec)
        elif export_mode == "synthetic_demo":
            if data_cls == "SYNTHETIC_DEMO":
                eligible.append(rec)
        elif export_mode == "internal_research":
            if data_cls in ("PUBLIC", "INTERNAL", "SYNTHETIC_DEMO"):
                eligible.append(rec)

    return eligible


def export_metadata(
    conn: sqlite3.Connection,
    output_dir: str | Path,
    export_mode: str,
    formats: Optional[List[str]] = None,
    approval_reference: Optional[str] = None,
) -> ExportManifest:
    """Export eligible metadata records to CSV, JSON, JSONL, SQLite, and DuckDB with a manifest."""
    if export_mode == "approved_public" and not approval_reference:
        raise ValueError("approved_public export requires an explicit approval_reference")

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    formats = formats or ["csv", "json", "jsonl", "sqlite", "duckdb"]

    records = filter_records_for_export(conn, export_mode)
    export_id = f"EXP-{uuid.uuid4().hex[:10].upper()}"
    ts = dt.datetime.now(dt.timezone.utc).isoformat()
    file_hashes: Dict[str, str] = {}

    flat_rows = [
        {
            "metadata_id": r["metadata_id"],
            "judgment_id": r["judgment_id"],
            "source_identifier": r["source_identifier"],
            "source_document_id": r["source_document_id"],
            "court_name_normalised": r.get("court_information", {}).get("court_name_normalised"),
            "court_level": r.get("court_information", {}).get("court_level"),
            "case_number_normalised": r.get("case_information", {}).get("case_number_normalised"),
            "case_type_normalised": r.get("case_information", {}).get("case_type_normalised"),
            "judgment_date": r.get("decision_information", {}).get("judgment_date"),
            "human_review_status": r.get("quality_and_verification", {}).get("human_review_status"),
            "data_classification": r.get("classification_and_access", {}).get("data_classification"),
            "source_url": r.get("provenance", {}).get("source_url"),
            "source_hash": r.get("provenance", {}).get("source_hash"),
        }
        for r in records
    ]

    if "json" in formats:
        p = out_dir / f"{export_mode}_metadata.json"
        p.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
        file_hashes[p.name] = _sha256(p)

    if "jsonl" in formats:
        p = out_dir / f"{export_mode}_metadata.jsonl"
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + ("\n" if records else ""), encoding="utf-8")
        file_hashes[p.name] = _sha256(p)

    if "csv" in formats:
        p = out_dir / f"{export_mode}_metadata.csv"
        fieldnames = list(flat_rows[0].keys()) if flat_rows else [
            "metadata_id", "judgment_id", "source_identifier", "source_document_id",
            "court_name_normalised", "court_level", "case_number_normalised",
            "case_type_normalised", "judgment_date", "human_review_status",
            "data_classification", "source_url", "source_hash",
        ]
        with open(p, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(flat_rows)
        file_hashes[p.name] = _sha256(p)

    if "sqlite" in formats:
        p = out_dir / f"{export_mode}_metadata.sqlite"
        if p.exists():
            p.unlink()
        sconn = sqlite3.connect(str(p))
        sconn.execute(
            """
            CREATE TABLE exported_judgment_metadata (
                metadata_id TEXT PRIMARY KEY,
                judgment_id TEXT,
                source_identifier TEXT,
                source_document_id TEXT,
                court_name_normalised TEXT,
                court_level TEXT,
                case_number_normalised TEXT,
                case_type_normalised TEXT,
                judgment_date TEXT,
                human_review_status TEXT,
                data_classification TEXT,
                source_url TEXT,
                source_hash TEXT
            )
            """
        )
        for row in flat_rows:
            sconn.execute(
                "INSERT INTO exported_judgment_metadata VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                tuple(row.values()),
            )
        sconn.commit()
        sconn.close()
        file_hashes[p.name] = _sha256(p)

    if "duckdb" in formats:
        p = out_dir / f"{export_mode}_metadata.duckdb"
        if p.exists():
            p.unlink()
        dconn = duckdb.connect(str(p))
        dconn.execute(
            """
            CREATE TABLE exported_judgment_metadata (
                metadata_id VARCHAR PRIMARY KEY,
                judgment_id VARCHAR,
                source_identifier VARCHAR,
                source_document_id VARCHAR,
                court_name_normalised VARCHAR,
                court_level VARCHAR,
                case_number_normalised VARCHAR,
                case_type_normalised VARCHAR,
                judgment_date VARCHAR,
                human_review_status VARCHAR,
                data_classification VARCHAR,
                source_url VARCHAR,
                source_hash VARCHAR
            )
            """
        )
        for row in flat_rows:
            dconn.execute(
                "INSERT INTO exported_judgment_metadata VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                list(row.values()),
            )
        dconn.close()
        file_hashes[p.name] = _sha256(p)

    manifest = ExportManifest(
        export_id=export_id,
        export_timestamp=ts,
        export_mode=export_mode,
        schema_version="1.0.0",
        source_snapshot=f"sqlite_registry@{ts}",
        record_count=len(records),
        dataset_classification=export_mode.upper(),
        verification_status_filter="APPROVED_FOR_DOWNSTREAM_USE" if export_mode == "approved_public" else "ALL_ELIGIBLE",
        provenance_references=sorted({r["source_document_id"] for r in records}),
        file_hashes=file_hashes,
        approval_reference=approval_reference,
    )
    manifest_path = out_dir / f"{export_mode}_export_manifest.json"
    manifest_path.write_text(json.dumps(asdict(manifest), indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest
