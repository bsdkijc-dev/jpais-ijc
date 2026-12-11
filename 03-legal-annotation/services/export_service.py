"""Controlled annotation dataset export with strict verification and privacy gates."""

from __future__ import annotations

import csv
import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any

import duckdb

from database.models import utc_now_iso


EXPORT_TIERS = {
    "INTERNAL_CANDIDATE",
    "HUMAN_VERIFIED",
    "APPROVED_PUBLIC",
    "SYNTHETIC_DEMO",
}

VERIFIED_STATUSES = {"VERIFIED", "VERIFIED_WITH_CORRECTIONS"}
RESTRICTED_CLASSIFICATIONS = {"RESTRICTED", "CONFIDENTIAL"}


class ExportGateError(PermissionError):
    """Raised when an annotation violates release/privacy/verification gates."""


def filter_for_export_tier(
    annotations: list[dict[str, Any]],
    export_tier: str,
    release_approval_reference: str | None = None,
    strict: bool = True,
) -> list[dict[str, Any]]:
    if export_tier not in EXPORT_TIERS:
        raise ValueError(f"Unsupported export_tier: {export_tier}")

    if export_tier == "APPROVED_PUBLIC" and not release_approval_reference:
        raise ExportGateError("APPROVED_PUBLIC export requires a human release_approval_reference.")

    eligible: list[dict[str, Any]] = []
    for ann in annotations:
        classification = ann.get("classification", "INTERNAL")
        review_status = ann.get("review_status", "PENDING_HUMAN_REVIEW")

        if export_tier == "APPROVED_PUBLIC":
            if classification in RESTRICTED_CLASSIFICATIONS:
                if strict:
                    raise ExportGateError(
                        f"Blocked RESTRICTED/CONFIDENTIAL annotation {ann.get('annotation_id')} from public export."
                    )
                continue
            if review_status not in VERIFIED_STATUSES:
                if strict:
                    raise ExportGateError(
                        f"Blocked unverified annotation {ann.get('annotation_id')} ({review_status}) from public export."
                    )
                continue
        elif export_tier == "HUMAN_VERIFIED":
            if review_status not in VERIFIED_STATUSES:
                if strict:
                    raise ExportGateError(
                        f"Blocked unverified annotation {ann.get('annotation_id')} from HUMAN_VERIFIED export."
                    )
                continue
        elif export_tier == "SYNTHETIC_DEMO":
            if classification != "S0_SYNTHETIC":
                if strict:
                    raise ExportGateError(
                        f"Blocked non-synthetic annotation {ann.get('annotation_id')} from SYNTHETIC_DEMO export."
                    )
                continue

        eligible.append(ann)
    return eligible


def build_export_manifest(
    *,
    export_id: str,
    export_tier: str,
    records: list[dict[str, Any]],
    release_approval_reference: str | None = None,
) -> dict[str, Any]:
    judgment_ids = sorted({r["judgment_id"] for r in records})
    schema_versions = sorted({r.get("schema_version", "1.0") for r in records})
    classifications = sorted({r.get("classification", "S0_SYNTHETIC") for r in records})
    verification_statuses = sorted({r.get("review_status", "PENDING_HUMAN_REVIEW") for r in records})
    source_refs = []
    for r in records:
        for ev in r.get("source_evidence", []):
            source_refs.append(
                {
                    "annotation_id": r["annotation_id"],
                    "document_id": ev.get("document_id"),
                    "section_label": ev.get("section_label"),
                    "source_text_hash": ev.get("source_text_hash"),
                }
            )
    return {
        "export_id": export_id,
        "export_tier": export_tier,
        "judgment_ids": judgment_ids,
        "record_count": len(records),
        "annotation_schema_version": schema_versions[0] if len(schema_versions) == 1 else schema_versions,
        "annotation_versions": sorted({r.get("annotation_version", 1) for r in records}),
        "source_references": source_refs,
        "verification_statuses": verification_statuses,
        "provenance": "SHA256_PASSAGE_GROUNDED",
        "classification": classifications,
        "release_approval_reference": release_approval_reference,
        "exported_at": utc_now_iso(),
    }


def export_dataset(
    annotations: list[dict[str, Any]],
    output_dir: str | Path,
    export_tier: str,
    formats: tuple[str, ...] = ("json", "jsonl", "csv", "sqlite", "duckdb"),
    release_approval_reference: str | None = None,
    strict: bool = True,
) -> dict[str, Any]:
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    filtered = filter_for_export_tier(
        annotations,
        export_tier=export_tier,
        release_approval_reference=release_approval_reference,
        strict=strict,
    )
    export_id = f"EXP-{export_tier}-{uuid.uuid4().hex[:8].upper()}"
    manifest = build_export_manifest(
        export_id=export_id,
        export_tier=export_tier,
        records=filtered,
        release_approval_reference=release_approval_reference,
    )
    (out_path / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    generated_files: dict[str, str] = {"manifest": str(out_path / "manifest.json")}

    if "json" in formats:
        p = out_path / "annotations.json"
        p.write_text(json.dumps({"manifest": manifest, "records": filtered}, indent=2, ensure_ascii=False), encoding="utf-8")
        generated_files["json"] = str(p)

    if "jsonl" in formats:
        p = out_path / "annotations.jsonl"
        with p.open("w", encoding="utf-8") as fh:
            for r in filtered:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        generated_files["jsonl"] = str(p)

    if "csv" in formats:
        p = out_path / "annotations.csv"
        fieldnames = [
            "annotation_id",
            "judgment_id",
            "schema_version",
            "annotation_version",
            "jurisdiction_domain",
            "annotation_type",
            "classification",
            "origin",
            "confidence",
            "confidence_level",
            "review_status",
            "label",
            "description",
            "created_at",
        ]
        with p.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            for r in filtered:
                writer.writerow(
                    {
                        "annotation_id": r["annotation_id"],
                        "judgment_id": r["judgment_id"],
                        "schema_version": r.get("schema_version", "1.0"),
                        "annotation_version": r.get("annotation_version", 1),
                        "jurisdiction_domain": r.get("jurisdiction_domain", "GENERAL_CIVIL"),
                        "annotation_type": r["annotation_type"],
                        "classification": r.get("classification", "S0_SYNTHETIC"),
                        "origin": r["origin"],
                        "confidence": r["confidence"],
                        "confidence_level": r.get("confidence_level", "MODERATE"),
                        "review_status": r["review_status"],
                        "label": r.get("content", {}).get("label", ""),
                        "description": r.get("content", {}).get("description", ""),
                        "created_at": r["created_at"],
                    }
                )
        generated_files["csv"] = str(p)

    if "sqlite" in formats:
        p = out_path / "annotations_export.db"
        if p.exists():
            p.unlink()
        conn = sqlite3.connect(str(p))
        conn.execute(
            """
            CREATE TABLE exported_annotations (
                annotation_id TEXT PRIMARY KEY,
                judgment_id TEXT NOT NULL,
                annotation_type TEXT NOT NULL,
                classification TEXT NOT NULL,
                origin TEXT NOT NULL,
                confidence REAL NOT NULL,
                review_status TEXT NOT NULL,
                payload_json TEXT NOT NULL
            )
            """
        )
        for r in filtered:
            conn.execute(
                "INSERT INTO exported_annotations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    r["annotation_id"],
                    r["judgment_id"],
                    r["annotation_type"],
                    r.get("classification", "S0_SYNTHETIC"),
                    r["origin"],
                    float(r["confidence"]),
                    r["review_status"],
                    json.dumps(r, ensure_ascii=False),
                ),
            )
        conn.commit()
        conn.close()
        generated_files["sqlite"] = str(p)

    if "duckdb" in formats:
        p = out_path / "annotations_export.duckdb"
        if p.exists():
            p.unlink()
        dconn = duckdb.connect(str(p))
        dconn.execute(
            """
            CREATE TABLE exported_annotations (
                annotation_id VARCHAR PRIMARY KEY,
                judgment_id VARCHAR,
                annotation_type VARCHAR,
                classification VARCHAR,
                origin VARCHAR,
                confidence DOUBLE,
                review_status VARCHAR,
                payload_json VARCHAR
            )
            """
        )
        for r in filtered:
            dconn.execute(
                "INSERT INTO exported_annotations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    r["annotation_id"],
                    r["judgment_id"],
                    r["annotation_type"],
                    r.get("classification", "S0_SYNTHETIC"),
                    r["origin"],
                    float(r["confidence"]),
                    r["review_status"],
                    json.dumps(r, ensure_ascii=False),
                ],
            )
        dconn.close()
        generated_files["duckdb"] = str(p)

    return {"manifest": manifest, "files": generated_files, "record_count": len(filtered)}
