"""Integration tests for end-to-end pipeline, local FTS5 retrieval, adapters, and dashboard access."""

from __future__ import annotations

import json

from dashboard.data_access import fetch_domain_scorecard, fetch_governance_summary, fetch_overview_metrics, fetch_public_safe_datasets
from src.benchmarks.runner import run_synthetic_benchmark_suite
from src.database.connection import transaction
from src.database.repository import register_dataset
from src.integrations.retrieval_adapter import LocalFTS5RetrievalAdapter
from src.integrations.upstream_adapters import KnowledgeGraphAdapter, collect_integration_statuses
from src.reporting.generator import generate_all_reports


def test_end_to_end_run_and_reports(temp_db, tmp_path):
    res = run_synthetic_benchmark_suite(db_path=temp_db)
    assert res["run_status"] == "COMPLETED"
    assert len(res["domain_results"]) == 10

    rep_dir = tmp_path / "reports"
    with transaction(temp_db) as conn:
        rep = generate_all_reports(conn, res["evaluation_run_id"], reports_dir=rep_dir)
    assert rep["report_count"] == 19
    scorecard = json.loads((rep_dir / "implementation" / "integrated_scorecard.json").read_text(encoding="utf-8"))
    assert scorecard["is_synthetic"] is True
    assert len(scorecard["domains"]) == 10


def test_local_fts5_retrieval_adapter_real_bm25():
    docs = [
        {"doc_id": "SYN-R1", "title": "Wanprestasi", "body": "perjanjian jual beli tanah wanprestasi ganti rugi", "judgment_date": "2025-01-10"},
        {"doc_id": "SYN-R2", "title": "Pidana", "body": "tindak pidana pencurian pemberatan", "judgment_date": "2025-02-10"},
    ]
    adapter = LocalFTS5RetrievalAdapter(docs)
    out = adapter.search("wanprestasi jual beli", limit=2)
    assert out["backend"] == "sqlite_fts5_bm25"
    assert out["qdrant_status"] == "OPTIONAL_NOT_CONNECTED"
    assert out["retrieved_ids"][0] == "SYN-R1"


def test_kg_adapter_honestly_reports_neo4j_not_connected():
    kg = KnowledgeGraphAdapter()
    assert kg.neo4j_status == "NOT_CONNECTED_SANDBOX"


def test_integration_statuses_list():
    statuses = collect_integration_statuses()
    assert len(statuses) == 8
    assert all("adapter_mode" in s for s in statuses)


def test_dashboard_overview_and_scorecard(temp_db):
    res = run_synthetic_benchmark_suite(db_path=temp_db)
    ov = fetch_overview_metrics(db_path=temp_db)
    assert ov["runs_count"] == 1
    assert ov["latest_run"]["evaluation_run_id"] == res["evaluation_run_id"]
    sc = fetch_domain_scorecard(res["evaluation_run_id"], db_path=temp_db)
    assert "corpus" in sc and "privacy" in sc


def test_dashboard_public_export_control_hides_unapproved(temp_db):
    with transaction(temp_db) as conn:
        register_dataset(conn, "DS-RESTRICTED", "Internal Only", "APPROVED_INTERNAL", "PIDANA", "1.0", "x.json", "x.json", "d" * 64, 5)
    pub = fetch_public_safe_datasets(db_path=temp_db, public_only=True)
    assert all(d["dataset_id"] != "DS-RESTRICTED" for d in pub)
    all_ds = fetch_public_safe_datasets(db_path=temp_db, public_only=False)
    assert any(d["dataset_id"] == "DS-RESTRICTED" for d in all_ds)


def test_dashboard_governance_summary(temp_db):
    run_synthetic_benchmark_suite(db_path=temp_db)
    gov = fetch_governance_summary(db_path=temp_db)
    assert gov["non_reproducible_runs"] == 0
