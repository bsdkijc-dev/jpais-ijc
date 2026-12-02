"""Read-only dashboard data access layer with strict public-mode privacy filtering."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from src.database.connection import get_connection


def fetch_overview_metrics(db_path: str | Path | None = None) -> dict[str, Any]:
    conn = get_connection(db_path)
    try:
        benchmarks = conn.execute("SELECT COUNT(*) FROM evaluation_benchmarks").fetchone()[0]
        datasets = conn.execute("SELECT COUNT(*) FROM evaluation_datasets").fetchone()[0]
        runs = conn.execute("SELECT COUNT(*) FROM evaluation_runs").fetchone()[0]
        latest = conn.execute(
            "SELECT evaluation_run_id, run_status, reviewer_status, is_synthetic, execution_timestamp FROM evaluation_runs ORDER BY execution_timestamp DESC LIMIT 1"
        ).fetchone()
        pending_reviews = conn.execute(
            "SELECT COUNT(*) FROM evaluation_runs WHERE reviewer_status IN ('UNDER_REVIEW', 'NEEDS_CORRECTION', 'DRAFT')"
        ).fetchone()[0]
        return {
            "benchmarks_count": benchmarks,
            "datasets_count": datasets,
            "runs_count": runs,
            "latest_run": dict(latest) if latest else None,
            "outstanding_human_reviews": pending_reviews,
        }
    finally:
        conn.close()


def fetch_public_safe_datasets(db_path: str | Path | None = None, public_only: bool = True) -> list[dict[str, Any]]:
    """In public_only mode, never expose restricted or unapproved datasets."""
    conn = get_connection(db_path)
    try:
        if public_only:
            rows = conn.execute(
                "SELECT * FROM evaluation_datasets WHERE approval_status = 'APPROVED_FOR_PUBLIC_RELEASE'"
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM evaluation_datasets").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def fetch_domain_scorecard(evaluation_run_id: str, db_path: str | Path | None = None) -> dict[str, Any]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT domain, metric_name, metric_value, threshold, passed FROM evaluation_metrics WHERE evaluation_run_id = ?",
            (evaluation_run_id,),
        ).fetchall()
        out: dict[str, list[dict[str, Any]]] = {}
        for r in rows:
            out.setdefault(r["domain"], []).append(dict(r))
        return out
    finally:
        conn.close()


def fetch_governance_summary(db_path: str | Path | None = None) -> dict[str, Any]:
    conn = get_connection(db_path)
    try:
        approvals = [dict(r) for r in conn.execute("SELECT * FROM human_approvals ORDER BY decided_at DESC").fetchall()]
        non_repro = conn.execute(
            "SELECT COUNT(*) FROM evaluation_runs WHERE run_status IN ('NON_REPRODUCIBLE', 'INCOMPLETE')"
        ).fetchone()[0]
        return {"approvals": approvals, "non_reproducible_runs": non_repro}
    finally:
        conn.close()
