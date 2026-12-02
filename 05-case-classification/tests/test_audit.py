"""Tests for audit logging, JSON export, database integrity, and bias monitoring."""

from __future__ import annotations

import json
from pathlib import Path

from interfaces.downstream_exporter import DownstreamExporter
from src.bias_monitor import BiasMonitor
from src.classification_engine import ClassificationEngine
from src.database import ClassificationDatabase

ROOT = Path(__file__).resolve().parent.parent


def test_28_audit_logging(tmp_path):
    db = ClassificationDatabase(tmp_path / "audit.sqlite")
    db.initialise()
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    engine = ClassificationEngine(db=db)
    engine.classify_judgment(pilot[0], dry_run=False)
    logs = db.fetch_audit_logs()
    assert len(logs) >= 1
    assert all(l["action"] == "SAVE_VERSION" for l in logs)


def test_38_json_export(tmp_path):
    db = ClassificationDatabase(tmp_path / "export.sqlite")
    db.initialise()
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    ClassificationEngine(db=db).classify_judgment(pilot[0], dry_run=False)
    out = DownstreamExporter(db).write_json_export(tmp_path / "kg.json")
    data = json.loads(out.read_text(encoding="utf-8"))
    assert len(data["knowledge_graph_triples"]) >= 1
    assert len(data["sovereign_memory_records"]) >= 1


def test_39_database_integrity_19_tables(tmp_path):
    db = ClassificationDatabase(tmp_path / "schema.sqlite")
    db.initialise()
    tables = db.list_tables()
    expected = {
        "judgments",
        "classification_records",
        "classification_candidates",
        "classification_dimensions",
        "taxonomy_concepts",
        "classification_evidence",
        "classification_rules",
        "classification_rule_versions",
        "classification_methods",
        "classification_explanations",
        "alternative_candidates",
        "model_registry",
        "model_evaluations",
        "evaluation_datasets",
        "human_reviews",
        "review_decisions",
        "classification_versions",
        "classification_disagreements",
        "audit_logs",
    }
    assert expected.issubset(set(tables))


def test_bias_monitor_distinguishes_coverage_from_judicial_bias(tmp_path):
    db = ClassificationDatabase(tmp_path / "bias.sqlite")
    db.initialise()
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    ClassificationEngine(db=db).classify_judgment(pilot[0], dry_run=False)
    diag = BiasMonitor(db).generate_diagnostics()
    assert "not judicial bias" in diag["interpretation_note"]
