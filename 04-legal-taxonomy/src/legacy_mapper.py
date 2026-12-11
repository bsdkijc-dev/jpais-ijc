"""Non-destructive legacy data mapping engine for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, List

import yaml

from .models import VALID_MAPPING_TYPES, LegacyMappingModel, ValidationIssue
from .taxonomy_manager import utc_now


class LegacyMapper:
    """Handles non-destructive legacy mapping proposals with dry-run default."""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def import_mappings_file(self, yaml_path: Path, dry_run: bool = True) -> Dict[str, Any]:
        data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
        raw_mappings = data.get("mappings", [])
        results: List[Dict[str, Any]] = []
        accepted = 0
        rejected = 0

        for item in raw_mappings:
            m = LegacyMappingModel(**item)
            # Enforce non-auto-approval of CLOSE_MATCH or AMBIGUOUS
            if m.mapping_type in {"CLOSE_MATCH", "AMBIGUOUS"} and m.review_status == "APPROVED" and not m.reviewer:
                rejected += 1
                results.append({"legacy_record_id": m.legacy_record_id, "status": "BLOCKED_AMBIGUOUS_NO_REVIEWER"})
                continue

            accepted += 1
            results.append({"legacy_record_id": m.legacy_record_id, "status": "WOULD_IMPORT" if dry_run else "IMPORTED"})

            if not dry_run:
                self.conn.execute(
                    """
                    INSERT OR REPLACE INTO taxonomy_mappings (
                        legacy_record_id, legacy_label, legacy_source, proposed_concept_id,
                        mapping_type, mapping_rationale, mapping_confidence,
                        source_reference, review_status, reviewer, review_date
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        m.legacy_record_id,
                        m.legacy_label,
                        m.legacy_source,
                        m.proposed_concept_id,
                        m.mapping_type,
                        m.mapping_rationale,
                        m.mapping_confidence,
                        m.source_reference,
                        m.review_status,
                        m.reviewer,
                        m.review_date,
                    ),
                )

        if not dry_run:
            self.conn.execute(
                """
                INSERT INTO taxonomy_import_batches (source_path, dry_run, records_processed, status, created_at)
                VALUES (?, 0, ?, 'COMPLETED', ?)
                """,
                (str(yaml_path), len(raw_mappings), utc_now()),
            )
            self.conn.commit()

        return {
            "dry_run": dry_run,
            "total": len(raw_mappings),
            "accepted": accepted,
            "rejected": rejected,
            "details": results,
        }


def validate_mappings(conn: sqlite3.Connection) -> List[ValidationIssue]:
    issues: List[ValidationIssue] = []
    rows = conn.execute("SELECT * FROM taxonomy_mappings").fetchall()
    concept_ids = {r["concept_id"] for r in conn.execute("SELECT concept_id FROM concepts").fetchall()}

    for r in rows:
        lid = r["legacy_record_id"]
        mtype = r["mapping_type"]
        cid = r["proposed_concept_id"]

        if mtype not in VALID_MAPPING_TYPES:
            issues.append(ValidationIssue(
                severity="ERROR", validator="legacy_mapper", code="INVALID_MAPPING_TYPE",
                concept_id=cid, message=f"Mapping '{lid}' has invalid mapping_type '{mtype}'."
            ))

        if cid and cid != "UNMAPPED" and cid not in concept_ids:
            issues.append(ValidationIssue(
                severity="ERROR", validator="legacy_mapper", code="INVALID_MAPPING_TARGET",
                concept_id=cid, message=f"Mapping '{lid}' targets unknown concept '{cid}'."
            ))

        if mtype in {"CLOSE_MATCH", "AMBIGUOUS"} and r["review_status"] == "APPROVED" and not r["reviewer"]:
            issues.append(ValidationIssue(
                severity="ERROR", validator="legacy_mapper", code="AUTO_APPROVED_UNCERTAIN_MAPPING",
                concept_id=cid, message=f"Mapping '{lid}' ({mtype}) cannot be APPROVED without human reviewer."
            ))

    return issues
