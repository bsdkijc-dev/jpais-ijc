"""Legal source and provenance validator for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

import sqlite3
from typing import List

from .models import ValidationIssue


def validate_provenance(conn: sqlite3.Connection) -> List[ValidationIssue]:
    issues: List[ValidationIssue] = []

    concepts = conn.execute("SELECT concept_id, status, is_synthetic FROM concepts").fetchall()
    for c in concepts:
        cid = c["concept_id"]
        status = c["status"]

        prov_rows = conn.execute(
            "SELECT * FROM concept_provenance WHERE concept_id = ?", (cid,)
        ).fetchall()
        src_rows = conn.execute(
            """
            SELECT ls.source_id, ls.verification_status
            FROM legal_source_references lsr
            JOIN legal_sources ls ON lsr.source_id = ls.source_id
            WHERE lsr.concept_id = ?
            """,
            (cid,),
        ).fetchall()

        if not prov_rows:
            issues.append(ValidationIssue(
                severity="ERROR", validator="provenance_validator", code="MISSING_PROVENANCE",
                concept_id=cid, message=f"Concept '{cid}' has no provenance records."
            ))

        if not src_rows:
            issues.append(ValidationIssue(
                severity="WARNING", validator="provenance_validator", code="MISSING_LEGAL_SOURCE_REF",
                concept_id=cid, message=f"Concept '{cid}' has no linked legal source in source-registry."
            ))

        if status in {"APPROVED", "ACTIVE"}:
            has_verified = any(r["verification_status"] == "VERIFIED" for r in src_rows)
            if not has_verified:
                issues.append(ValidationIssue(
                    severity="ERROR", validator="provenance_validator", code="UNVERIFIED_APPROVED_CONCEPT",
                    concept_id=cid,
                    message=f"Concept '{cid}' is '{status}' without a VERIFIED legal source."
                ))

    return issues
