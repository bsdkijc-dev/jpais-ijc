"""Corpus quality indicators service (clearly separating technical vs. approval stages)."""

from __future__ import annotations

import sqlite3
from typing import Any


def compute_corpus_quality_indicators(conn: sqlite3.Connection) -> dict[str, Any]:
    """Compute corpus quality metrics without conflating technical validity and release approval."""
    total_registered = conn.execute("SELECT COUNT(*) FROM corpus_documents").fetchone()[0]
    technically_valid = conn.execute(
        "SELECT COUNT(*) FROM corpus_documents WHERE document_integrity_status = 'VALID'"
    ).fetchone()[0]
    corrupted_count = conn.execute(
        "SELECT COUNT(*) FROM corpus_documents WHERE document_integrity_status = 'CORRUPTED'"
    ).fetchone()[0]
    metadata_verified = conn.execute(
        "SELECT COUNT(DISTINCT corpus_document_id) FROM quality_reviews WHERE metadata_verified = 1"
    ).fetchone()[0]
    privacy_screened = conn.execute(
        "SELECT COUNT(*) FROM corpus_documents WHERE privacy_review_status != 'NOT_SCREENED'"
    ).fetchone()[0]
    privacy_reviewed = conn.execute(
        """
        SELECT COUNT(*) FROM corpus_documents
        WHERE privacy_review_status IN ('REVIEWED_RESTRICTED', 'REVIEWED_ELIGIBLE_FOR_NEXT_GATE', 'REJECTED_FOR_RELEASE')
        """
    ).fetchone()[0]
    human_reviewed = conn.execute(
        "SELECT COUNT(DISTINCT target_id) FROM human_review_records WHERE target_type IN ('DOCUMENT', 'PRIVACY', 'RELEASE')"
    ).fetchone()[0]
    eligible_for_next_stage = conn.execute(
        "SELECT COUNT(*) FROM corpus_documents WHERE release_status IN ('ELIGIBLE_FOR_METADATA_EXTRACTION', 'APPROVED_FOR_RELEASE')"
    ).fetchone()[0]
    approved_for_publication = conn.execute(
        "SELECT COUNT(*) FROM corpus_documents WHERE release_status = 'APPROVED_FOR_RELEASE'"
    ).fetchone()[0]

    exact_duplicates = conn.execute(
        """
        SELECT COUNT(*) FROM duplicate_candidates dc
        JOIN duplicate_groups dg ON dc.duplicate_group_id = dg.duplicate_group_id
        WHERE dg.detection_level = 'LEVEL_1_EXACT_SHA256'
        """
    ).fetchone()[0]
    potential_duplicates = conn.execute(
        "SELECT COUNT(*) FROM duplicate_candidates"
    ).fetchone()[0]

    missing_source = conn.execute(
        "SELECT COUNT(*) FROM corpus_documents WHERE source_id IS NULL OR source_id = ''"
    ).fetchone()[0]
    missing_provenance = conn.execute(
        """
        SELECT COUNT(*) FROM corpus_documents d
        LEFT JOIN provenance_records p ON d.corpus_document_id = p.corpus_document_id
        WHERE p.provenance_id IS NULL OR p.provenance_verified = 0
        """
    ).fetchone()[0]

    by_source = [
        dict(r)
        for r in conn.execute(
            "SELECT source_id, COUNT(*) AS count FROM corpus_documents GROUP BY source_id ORDER BY source_id"
        ).fetchall()
    ]
    by_court = [
        dict(r)
        for r in conn.execute(
            "SELECT COALESCE(court_name, 'UNSPECIFIED') AS court_name, COUNT(*) AS count FROM corpus_documents GROUP BY court_name"
        ).fetchall()
    ]
    by_case_type = [
        dict(r)
        for r in conn.execute(
            "SELECT COALESCE(case_type, 'UNSPECIFIED') AS case_type, COUNT(*) AS count FROM corpus_documents GROUP BY case_type"
        ).fetchall()
    ]
    by_year = [
        dict(r)
        for r in conn.execute(
            "SELECT COALESCE(substr(judgment_date, 1, 4), 'UNVERIFIED') AS year, COUNT(*) AS count FROM corpus_documents GROUP BY year"
        ).fetchall()
    ]

    valid_pdf_pct = round((technically_valid / total_registered) * 100.0, 2) if total_registered > 0 else 0.0
    privacy_coverage_pct = round((privacy_screened / total_registered) * 100.0, 2) if total_registered > 0 else 0.0
    human_review_pct = round((human_reviewed / total_registered) * 100.0, 2) if total_registered > 0 else 0.0

    return {
        "stage_counts": {
            "total_registered": total_registered,
            "technically_valid": technically_valid,
            "metadata_verified": metadata_verified,
            "privacy_reviewed": privacy_reviewed,
            "human_reviewed": human_reviewed,
            "eligible_for_next_stage": eligible_for_next_stage,
            "approved_for_publication": approved_for_publication,
        },
        "quality_rates": {
            "valid_pdf_percentage": valid_pdf_pct,
            "corrupted_document_count": corrupted_count,
            "exact_duplicate_count": exact_duplicates,
            "potential_duplicate_count": potential_duplicates,
            "missing_source_count": missing_source,
            "missing_provenance_count": missing_provenance,
            "privacy_screening_coverage_pct": privacy_coverage_pct,
            "human_review_completion_pct": human_review_pct,
        },
        "breakdowns": {
            "by_source": by_source,
            "by_court": by_court,
            "by_case_type": by_case_type,
            "by_year": by_year,
        },
    }
