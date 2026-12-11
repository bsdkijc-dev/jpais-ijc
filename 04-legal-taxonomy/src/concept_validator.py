"""Concept-level validation rules for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

import re
import sqlite3
from typing import List

from .models import (
    VALID_CONCEPT_TYPES,
    VALID_LANGUAGES,
    VALID_REVIEW_STATUSES,
    VALID_STATUSES,
    ValidationIssue,
)

CONCEPT_ID_RE = re.compile(r"^JPAIS-TAX-[0-9]{6}$")
SYNTHETIC_LABEL_MARKER = "SYNTHETIC — NOT AN OFFICIAL LEGAL CLASSIFICATION"


def validate_concepts(conn: sqlite3.Connection) -> List[ValidationIssue]:
    issues: List[ValidationIssue] = []

    rows = conn.execute("SELECT * FROM concepts").fetchall()
    seen_pref: dict[tuple[str, str, str], str] = {}

    for r in rows:
        cid = r["concept_id"]
        if not CONCEPT_ID_RE.match(cid):
            issues.append(ValidationIssue(
                severity="ERROR", validator="concept_validator", code="INVALID_CONCEPT_ID",
                concept_id=cid, message=f"Concept ID '{cid}' does not match ^JPAIS-TAX-[0-9]{{6}}$."
            ))

        if r["concept_type"] not in VALID_CONCEPT_TYPES:
            issues.append(ValidationIssue(
                severity="ERROR", validator="concept_validator", code="INVALID_CONCEPT_TYPE",
                concept_id=cid, message=f"Invalid concept_type '{r['concept_type']}'."
            ))

        if r["language"] not in VALID_LANGUAGES:
            issues.append(ValidationIssue(
                severity="ERROR", validator="concept_validator", code="INVALID_LANGUAGE_TAG",
                concept_id=cid, message=f"Invalid language tag '{r['language']}'."
            ))

        if r["status"] not in VALID_STATUSES:
            issues.append(ValidationIssue(
                severity="ERROR", validator="concept_validator", code="INVALID_STATUS",
                concept_id=cid, message=f"Invalid status '{r['status']}'."
            ))

        if not r["review_status"] or r["review_status"] not in VALID_REVIEW_STATUSES:
            issues.append(ValidationIssue(
                severity="ERROR", validator="concept_validator", code="MISSING_OR_INVALID_REVIEW_STATUS",
                concept_id=cid, message=f"Invalid or missing review_status '{r['review_status']}'."
            ))

        pref_key = (r["scheme_id"], r["language"], r["preferred_label"].strip().lower())
        if pref_key in seen_pref:
            issues.append(ValidationIssue(
                severity="ERROR", validator="concept_validator", code="DUPLICATE_PREFERRED_LABEL",
                concept_id=cid,
                message=f"Duplicate preferred_label '{r['preferred_label']}' in scheme '{r['scheme_id']}' (also on {seen_pref[pref_key]})."
            ))
        else:
            seen_pref[pref_key] = cid

        def_row = conn.execute(
            "SELECT definition FROM concept_definitions WHERE concept_id = ? AND language = ?",
            (cid, r["language"]),
        ).fetchone()
        if not def_row or not def_row["definition"].strip():
            issues.append(ValidationIssue(
                severity="WARNING", validator="concept_validator", code="MISSING_DEFINITION",
                concept_id=cid, message=f"Concept '{cid}' is missing a substantive definition."
            ))

        if r["is_synthetic"]:
            notice = r["synthetic_notice"] or ""
            if SYNTHETIC_LABEL_MARKER not in notice:
                issues.append(ValidationIssue(
                    severity="ERROR", validator="concept_validator", code="UNLABELLED_SYNTHETIC_CONCEPT",
                    concept_id=cid,
                    message=f"Synthetic concept '{cid}' must carry '{SYNTHETIC_LABEL_MARKER}'."
                ))

    return issues
