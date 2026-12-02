"""Tests for multi-format exports, privacy gates, backup/restore, and security config."""

import json
import xml.etree.ElementTree as ET

import pytest
from src.graph_exporter import export_graph
from src.graph_manager import Neo4jGraphBackend, SQLiteGraphBackend
from src.graph_schema import DataClassification
from src.ingestion_pipeline import ingest_dataset
from src.node_builder import build_node


def test_export_json(mvp_backend, tmp_path):
    expected = len(mvp_backend.get_all_nodes())
    manifest = export_graph(mvp_backend, tmp_path, fmt="json")
    assert manifest["node_count"] == expected
    data = json.loads((tmp_path / "knowledge_graph.json").read_text(encoding="utf-8"))
    assert len(data["nodes"]) == expected


def test_export_csv(mvp_backend, tmp_path):
    manifest = export_graph(mvp_backend, tmp_path, fmt="csv")
    assert len(manifest["exported_files"]) == 2
    assert (tmp_path / "nodes.csv").exists()
    assert (tmp_path / "relationships.csv").exists()


def test_export_graphml(mvp_backend, tmp_path):
    export_graph(mvp_backend, tmp_path, fmt="graphml")
    tree = ET.parse(tmp_path / "knowledge_graph.graphml")
    assert tree.getroot().tag.endswith("graphml")


def test_export_rdf_turtle_and_jsonld(mvp_backend, tmp_path):
    export_graph(mvp_backend, tmp_path, fmt="turtle")
    ttl = (tmp_path / "knowledge_graph.ttl").read_text(encoding="utf-8")
    assert "@prefix jpais:" in ttl

    export_graph(mvp_backend, tmp_path, fmt="jsonld")
    jsonld = json.loads((tmp_path / "knowledge_graph.jsonld").read_text(encoding="utf-8"))
    assert "@graph" in jsonld


def test_restricted_data_excluded_from_public_export(mvp_backend, tmp_path):
    baseline = len(mvp_backend.get_all_nodes())
    mvp_backend.upsert_node(
        build_node("Court", {"court_id": "SECRET-C", "court_name": "Confidential"}, DataClassification.P3)
    )
    manifest = export_graph(mvp_backend, tmp_path, fmt="json", public_only=True)
    assert manifest["node_count"] == baseline  # Restricted node excluded


def test_backup_restore_roundtrip_and_neo4j_security(mvp_backend, tmp_path, monkeypatch):
    baseline = len(mvp_backend.get_all_nodes())
    export_graph(mvp_backend, tmp_path, fmt="json", public_only=False)
    restored = SQLiteGraphBackend(":memory:")
    res = ingest_dataset(restored, tmp_path / "knowledge_graph.json", dry_run=False)
    assert res["rejected_records"] == 0
    assert len(restored.get_all_nodes()) == baseline
    restored.close()

    monkeypatch.delenv("NEO4J_PASSWORD", raising=False)
    with pytest.raises(RuntimeError):
        Neo4jGraphBackend()
