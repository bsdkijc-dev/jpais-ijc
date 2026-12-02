"""Tests 51-58: Memory Integrity, Maintenance, Evaluation Metrics, Security & End-to-End Workflow."""
from pathlib import Path
import yaml

from dashboard.app import get_dashboard_health
from src.evaluator import (
    RetrievalEvaluator,
    average_precision,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from src.memory_manager import compute_sha256
from src.memory_validator import MemoryValidator
from src.upstream_interfaces import DefaultGovernancePolicy, audit_upstream_modules

ROOT = Path(__file__).resolve().parent.parent


def test_51_memory_record_creation_and_stable_id(memory_manager):
    rec = {
        "memory_id": "JPAIS-MEM-000099",
        "memory_type": "LEGAL_ISSUE",
        "source_document_id": "DOC-SYNTH-099",
        "source_passage_id": "PAS-099",
        "content_reference": "Putusan Test hal. 1",
        "summary": "Isu uji stabilitas ID memori.",
        "language": "id",
        "source_hash": compute_sha256("DOC-SYNTH-099|PAS-099|Isu uji stabilitas ID memori."),
        "source_status": "SYNTHETIC_DEMO",
        "verification_status": "VERIFIED",
        "is_synthetic": True,
        "provenance": [{"source_document_id": "DOC-SYNTH-099", "source_hash": "abc", "retrieval_method": "TEST", "verification_status": "VERIFIED"}],
    }
    mid = memory_manager.ingest_memory_record(rec)
    assert mid == "JPAIS-MEM-000099"
    fetched = memory_manager.get_memory_record("JPAIS-MEM-000099")
    assert fetched["summary"] == "Isu uji stabilitas ID memori."


def test_52_duplicate_and_broken_reference_detection(memory_manager):
    # Insert a duplicate summary with broken taxonomy ref
    rec = memory_manager.get_memory_record("JPAIS-MEM-000001")
    rec["memory_id"] = "JPAIS-MEM-000888"
    rec["taxonomy_concept_id"] = "TAX-BROKEN-999"
    memory_manager.ingest_memory_record(rec)
    val = MemoryValidator(memory_manager).validate_all()
    assert val["passed"] is False
    assert "JPAIS-MEM-000888" in val["broken_taxonomy_refs"]
    assert len(val["duplicate_summaries"]) >= 1


def test_53_controlled_archival_preserves_audit_log(memory_manager):
    ok = memory_manager.archive_memory_record("JPAIS-MEM-000020", actor="reviewer_01", reason="Superseded test")
    assert ok is True
    rec = memory_manager.get_memory_record("JPAIS-MEM-000020")
    assert rec["verification_status"] == "REJECTED"
    logs = memory_manager.conn.execute("SELECT * FROM memory_audit_log WHERE memory_id = 'JPAIS-MEM-000020' AND action = 'ARCHIVE'").fetchall()
    assert len(logs) == 1


def test_54_fts5_index_rebuild(memory_manager):
    count = memory_manager.rebuild_fts_index()
    assert count == 19


def test_55_evaluation_metrics_accuracy():
    ret = ["A", "B", "C", "D", "E"]
    rel = ["B", "D"]
    assert precision_at_k(ret, rel, 5) == 0.4
    assert recall_at_k(ret, rel, 5) == 1.0
    assert reciprocal_rank(ret, rel) == 0.5
    assert round(average_precision(ret, rel), 4) == 0.5
    assert ndcg_at_k(ret, rel, 5) > 0.6


def test_56_retrieval_audit_and_latency_logged(orchestrator):
    res = orchestrator.retrieve("alat bukti elektronik hash SHA-256", top_k=5)
    assert res["latency_ms"] >= 0.0
    row = orchestrator.manager.conn.execute(
        "SELECT * FROM retrieval_audit_log WHERE retrieval_id = ?", (res["retrieval_id"],)
    ).fetchone()
    assert row is not None
    assert row["latency_ms"] >= 0.0


def test_57_security_and_local_only_config():
    cfg = yaml.safe_load((ROOT / "models" / "local-model-config.yaml").read_text(encoding="utf-8"))
    assert cfg["external_llm_calls_allowed"] is False
    assert cfg["security"]["no_hardcoded_credentials"] is True
    assert cfg["security"]["no_cloud_upload"] is True
    gov = DefaultGovernancePolicy()
    assert gov.is_source_allowed_for_retrieval("APPROVED_PUBLIC", allow_synthetic=False) is True
    assert gov.is_source_allowed_for_retrieval("SYNTHETIC_DEMO", allow_synthetic=False) is False


def test_58_end_to_end_evaluation_and_upstream_audit(orchestrator):
    ev = RetrievalEvaluator(orchestrator)
    results = ev.run_benchmark_suite(ROOT / "datasets" / "synthetic" / "eval_qrels.json")
    assert len(results) == 5
    assert results[4]["config_name"] == "5_graph_enhanced_hybrid"
    assert results[4]["citation_validity"] == 1.0
    upstream = audit_upstream_modules()
    assert len(upstream) == 7
    assert callable(get_dashboard_health)
