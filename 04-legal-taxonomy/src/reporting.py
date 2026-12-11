"""Automated validation runner and markdown report generator."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, List

from .concept_validator import validate_concepts
from .hierarchy_validator import validate_hierarchy
from .legacy_mapper import validate_mappings
from .models import ValidationIssue
from .provenance_validator import validate_provenance
from .temporal_validator import validate_temporal
from .taxonomy_manager import utc_now


def run_all_validations(conn: sqlite3.Connection, persist: bool = True) -> List[ValidationIssue]:
    issues: List[ValidationIssue] = []
    issues.extend(validate_concepts(conn))
    issues.extend(validate_hierarchy(conn))
    issues.extend(validate_provenance(conn))
    issues.extend(validate_temporal(conn))
    issues.extend(validate_mappings(conn))

    if persist:
        ts = utc_now()
        conn.execute("DELETE FROM taxonomy_validation_results")
        for iss in issues:
            conn.execute(
                """
                INSERT INTO taxonomy_validation_results (
                    run_timestamp, severity, validator, code, concept_id, message
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (ts, iss.severity, iss.validator, iss.code, iss.concept_id, iss.message),
            )
        conn.commit()

    return issues


def generate_all_reports(conn: sqlite3.Connection, reports_dir: Path) -> Dict[str, Path]:
    reports_dir.mkdir(parents=True, exist_ok=True)
    issues = run_all_validations(conn, persist=True)
    errors = [i for i in issues if i.severity == "ERROR"]
    warnings = [i for i in issues if i.severity == "WARNING"]

    # 1. taxonomy-inventory.md
    scheme_rows = conn.execute(
        """
        SELECT cs.scheme_id, cs.dimension_code, cs.preferred_label, COUNT(c.concept_id) AS cnt
        FROM concept_schemes cs
        LEFT JOIN concepts c ON cs.scheme_id = c.scheme_id
        GROUP BY cs.scheme_id
        ORDER BY cs.dimension_code
        """
    ).fetchall()
    total_concepts = conn.execute("SELECT COUNT(*) FROM concepts").fetchone()[0]
    synthetic_count = conn.execute("SELECT COUNT(*) FROM concepts WHERE is_synthetic = 1").fetchone()[0]

    inv_lines = [
        "# Taxonomy Inventory Report",
        "",
        f"**Generated:** {utc_now()}  ",
        f"**Total Concepts:** {total_concepts} (including {synthetic_count} synthetic test concepts)  ",
        "",
        "| Dimension | Scheme ID | Preferred Label (ID) | Concept Count |",
        "| :--- | :--- | :--- | :---: |",
    ]
    for r in scheme_rows:
        inv_lines.append(f"| {r['dimension_code']} | `{r['scheme_id']}` | {r['preferred_label']} | {r['cnt']} |")
    inv_path = reports_dir / "taxonomy-inventory.md"
    inv_path.write_text("\n".join(inv_lines) + "\n", encoding="utf-8")

    # 2. taxonomy-validation.md
    val_lines = [
        "# Taxonomy Validation Report",
        "",
        f"**Generated:** {utc_now()}  ",
        f"**Blocking Errors:** {len(errors)}  ",
        f"**Warnings:** {len(warnings)}  ",
        "",
    ]
    if not issues:
        val_lines.append("All validation checks passed with zero errors and zero warnings.")
    else:
        val_lines.append("| Severity | Validator | Code | Concept ID | Message |")
        val_lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for iss in issues:
            val_lines.append(
                f"| {iss.severity} | `{iss.validator}` | `{iss.code}` | `{iss.concept_id or '-'}` | {iss.message} |"
            )
    val_path = reports_dir / "taxonomy-validation.md"
    val_path.write_text("\n".join(val_lines) + "\n", encoding="utf-8")

    # 3. legacy-mapping-report.md
    map_rows = conn.execute("SELECT * FROM taxonomy_mappings ORDER BY legacy_record_id").fetchall()
    map_lines = [
        "# Legacy Mapping Report",
        "",
        f"**Generated:** {utc_now()}  ",
        "**Note:** Real legacy Excel workbook and MediaWiki dumps were not present; entries below are synthetic compatibility fixtures.",
        "",
        "| Legacy ID | Legacy Label | Proposed Concept | Mapping Type | Confidence | Review Status |",
        "| :--- | :--- | :--- | :--- | :---: | :--- |",
    ]
    for mr in map_rows:
        map_lines.append(
            f"| `{mr['legacy_record_id']}` | {mr['legacy_label']} | `{mr['proposed_concept_id']}` | `{mr['mapping_type']}` | {mr['mapping_confidence']:.2f} | `{mr['review_status']}` |"
        )
    map_path = reports_dir / "legacy-mapping-report.md"
    map_path.write_text("\n".join(map_lines) + "\n", encoding="utf-8")

    # 4. source-coverage-report.md
    src_rows = conn.execute(
        """
        SELECT ls.source_id, ls.document_identifier, ls.verification_status, COUNT(lsr.concept_id) AS refs
        FROM legal_sources ls
        LEFT JOIN legal_source_references lsr ON ls.source_id = lsr.source_id
        GROUP BY ls.source_id
        ORDER BY ls.source_id
        """
    ).fetchall()
    src_lines = [
        "# Legal Source Coverage & Provenance Report",
        "",
        f"**Generated:** {utc_now()}  ",
        "",
        "| Source ID | Document Identifier | Verification Status | Linked Concepts |",
        "| :--- | :--- | :--- | :---: |",
    ]
    for sr in src_rows:
        src_lines.append(
            f"| `{sr['source_id']}` | {sr['document_identifier']} | `{sr['verification_status']}` | {sr['refs']} |"
        )
    src_path = reports_dir / "source-coverage-report.md"
    src_path.write_text("\n".join(src_lines) + "\n", encoding="utf-8")

    # 5. human-review-queue.md
    rev_rows = conn.execute(
        """
        SELECT concept_id, preferred_label, scheme_id, status, review_status, is_synthetic
        FROM concepts
        WHERE review_status != 'APPROVED_BY_HUMAN'
        ORDER BY concept_id
        """
    ).fetchall()
    rev_lines = [
        "# Human Review Queue",
        "",
        f"**Generated:** {utc_now()}  ",
        f"**Pending Concepts:** {len(rev_rows)}  ",
        "",
        "| Concept ID | Preferred Label | Scheme ID | Status | Review Status | Synthetic |",
        "| :--- | :--- | :--- | :--- | :--- | :---: |",
    ]
    for rr in rev_rows:
        rev_lines.append(
            f"| `{rr['concept_id']}` | {rr['preferred_label']} | `{rr['scheme_id']}` | `{rr['status']}` | `{rr['review_status']}` | {'Yes' if rr['is_synthetic'] else 'No'} |"
        )
    rev_path = reports_dir / "human-review-queue.md"
    rev_path.write_text("\n".join(rev_lines) + "\n", encoding="utf-8")

    return {
        "taxonomy-inventory": inv_path,
        "taxonomy-validation": val_path,
        "legacy-mapping-report": map_path,
        "source-coverage-report": src_path,
        "human-review-queue": rev_path,
    }
