"""Database repository helpers for benchmarks, datasets, runs, metrics, errors, and approvals."""

from __future__ import annotations

import json
import sqlite3
import uuid
from typing import Any

from src.core.models import utc_now_iso


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


def log_audit(
    conn: sqlite3.Connection,
    actor_id: str,
    action: str,
    target_type: str,
    target_id: str,
    details: dict[str, Any] | None = None,
) -> str:
    audit_id = new_id("AUD")
    conn.execute(
        """
        INSERT INTO audit_logs (audit_id, actor_id, action, target_type, target_id, details_json, logged_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            audit_id,
            actor_id,
            action,
            target_type,
            target_id,
            json.dumps(details or {}, sort_keys=True),
            utc_now_iso(),
        ),
    )
    return audit_id


def ensure_error_category(
    conn: sqlite3.Connection,
    category_code: str,
    domain: str,
    severity: str,
    description: str = "",
) -> None:
    conn.execute(
        """
        INSERT OR IGNORE INTO error_categories (category_code, domain, severity, description)
        VALUES (?, ?, ?, ?)
        """,
        (category_code, domain, severity, description or category_code),
    )


def register_benchmark(
    conn: sqlite3.Connection,
    benchmark_id: str,
    benchmark_name: str,
    domain: str,
    source_type: str,
    version: str,
    config_hash: str,
    scenario_count: int = 0,
    description: str = "",
    status: str = "DRAFT",
) -> None:
    now = utc_now_iso()
    conn.execute(
        """
        INSERT OR IGNORE INTO evaluation_benchmarks
        (benchmark_id, benchmark_name, domain, source_type, description, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (benchmark_id, benchmark_name, domain, source_type, description, status, now, now),
    )
    conn.execute(
        """
        INSERT OR IGNORE INTO benchmark_versions
        (benchmark_version_id, benchmark_id, version, config_hash, scenario_count, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (new_id("BMV"), benchmark_id, version, config_hash, scenario_count, status, now),
    )


def register_dataset(
    conn: sqlite3.Connection,
    dataset_id: str,
    dataset_name: str,
    source_type: str,
    legal_domain: str,
    version: str,
    file_path: str,
    source_reference: str,
    source_hash: str,
    record_count: int,
    description: str = "",
    annotation_guideline_version: str = "1.0",
) -> str:
    now = utc_now_iso()
    conn.execute(
        """
        INSERT OR IGNORE INTO evaluation_datasets
        (dataset_id, dataset_name, dataset_description, source_type, legal_domain, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (dataset_id, dataset_name, description, source_type, legal_domain, now, now),
    )
    dv_id = f"{dataset_id}-v{version}"
    conn.execute(
        """
        INSERT OR IGNORE INTO dataset_versions
        (dataset_version_id, dataset_id, version, file_path, source_reference, source_hash, record_count, annotation_guideline_version, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (dv_id, dataset_id, version, file_path, source_reference, source_hash, record_count, annotation_guideline_version, now),
    )
    return dv_id
