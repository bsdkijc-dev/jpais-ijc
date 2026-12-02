"""Unit tests for SQLite schema, migrations, constraints, and JSON schemas."""

from __future__ import annotations

import json
import sqlite3

import pytest

from src.core.config import PACKAGE_ROOT
from src.database.connection import get_connection
from src.database.migrations import initialise_database

REQUIRED_TABLES = {
    "evaluation_benchmarks",
    "benchmark_versions",
    "evaluation_datasets",
    "dataset_versions",
    "dataset_records",
    "gold_standard_labels",
    "reviewer_assignments",
    "reviewer_decisions",
    "adjudication_records",
    "evaluation_runs",
    "evaluation_run_configs",
    "evaluation_metrics",
    "evaluation_results",
    "evaluation_errors",
    "error_categories",
    "regression_tests",
    "test_cases",
    "test_executions",
    "model_registry",
    "model_versions",
    "source_provenance",
    "privacy_assessments",
    "security_test_results",
    "human_approvals",
    "release_records",
    "audit_logs",
}


def test_all_26_tables_created(temp_db):
    conn = get_connection(temp_db)
    tables = {
        r["name"]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }
    conn.close()
    assert REQUIRED_TABLES.issubset(tables)


def test_migration_is_idempotent(temp_db):
    second = initialise_database(temp_db)
    assert second == []


def test_foreign_keys_enforced(temp_db):
    conn = get_connection(temp_db)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO benchmark_versions (benchmark_version_id, benchmark_id, version, config_hash, created_at) VALUES ('BV1', 'NONEXISTENT', '1.0', 'abc', '2026-01-01T00:00:00Z')"
        )
    conn.close()


def test_unique_constraint_on_model_name(temp_db):
    conn = get_connection(temp_db)
    conn.execute("INSERT INTO model_registry (model_id, model_name, model_family, created_at) VALUES ('M1', 'qwen2.5:3b', 'qwen', '2026-01-01T00:00:00Z')")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO model_registry (model_id, model_name, model_family, created_at) VALUES ('M2', 'qwen2.5:3b', 'qwen', '2026-01-01T00:00:00Z')")
    conn.close()


@pytest.mark.parametrize(
    "schema_file",
    [
        "benchmark.schema.json",
        "dataset.schema.json",
        "evaluation_run.schema.json",
        "evaluation_result.schema.json",
        "metric.schema.json",
        "approval.schema.json",
    ],
)
def test_json_schemas_valid_json(schema_file):
    path = PACKAGE_ROOT / "schemas" / schema_file
    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert "$schema" in data
    assert "properties" in data
    assert "required" in data
