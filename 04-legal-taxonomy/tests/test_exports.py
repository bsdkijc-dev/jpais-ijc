"""Tests for JSON, CSV, YAML, JSON-LD, Turtle exports, imports, DB reproducibility, and reports."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import yaml

from src.db import init_db
from src.reporting import generate_all_reports, run_all_validations
from src.taxonomy_exporter import TaxonomyExporter
from src.taxonomy_importer import TaxonomyImporter
from src.taxonomy_manager import TaxonomyManager

BASE_DIR = Path(__file__).resolve().parent.parent


def test_27_json_export(seeded_conn, tmp_path: Path):
    exp = TaxonomyExporter(seeded_conn)
    p = exp.export_json(tmp_path / "out.json")
    data = json.loads(p.read_text(encoding="utf-8"))
    assert len(data["concepts"]) == 38


def test_28_csv_export(seeded_conn, tmp_path: Path):
    exp = TaxonomyExporter(seeded_conn)
    p = exp.export_csv(tmp_path / "out.csv")
    with p.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 38


def test_29_yaml_export(seeded_conn, tmp_path: Path):
    exp = TaxonomyExporter(seeded_conn)
    p = exp.export_yaml(tmp_path / "out.yaml")
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    assert len(data["concepts"]) == 38


def test_30_jsonld_and_turtle_exports(seeded_conn, tmp_path: Path):
    exp = TaxonomyExporter(seeded_conn)
    jld = exp.export_jsonld(tmp_path / "out.jsonld")
    ttl = exp.export_turtle(tmp_path / "out.ttl")
    assert "skos:Concept" in jld.read_text(encoding="utf-8")
    assert "@prefix skos:" in ttl.read_text(encoding="utf-8")


def test_31_import_validation_roundtrip(empty_conn, seeded_conn, tmp_path: Path):
    # Export from seeded_conn, import into empty_conn (with schemes/sources first)
    exp = TaxonomyExporter(seeded_conn)
    jpath = exp.export_json(tmp_path / "roundtrip.json")

    mgr = TaxonomyManager(empty_conn)
    for sf in sorted((BASE_DIR / "schemes").glob("*/scheme.yaml")):
        from src.models import ConceptSchemeModel
        mgr.upsert_scheme(ConceptSchemeModel(**yaml.safe_load(sf.read_text(encoding="utf-8"))))

    imp = TaxonomyImporter(empty_conn)
    dry = imp.import_file(jpath, dry_run=True)
    assert dry["imported"] == 38
    real = imp.import_file(jpath, dry_run=False)
    assert real["imported"] == 38
    assert real["errors"] == []


def test_32_reproducible_database_creation(tmp_path: Path):
    db1 = tmp_path / "db1.sqlite"
    db2 = tmp_path / "db2.sqlite"
    c1 = init_db(db1, recreate=True)
    c2 = init_db(db2, recreate=True)
    res1 = TaxonomyManager(c1).load_repository_seed(BASE_DIR)
    res2 = TaxonomyManager(c2).load_repository_seed(BASE_DIR)
    assert res1 == res2


def test_33_report_generation(seeded_conn, tmp_path: Path):
    paths = generate_all_reports(seeded_conn, tmp_path / "reports")
    assert len(paths) == 5
    for p in paths.values():
        assert p.exists()
        assert p.stat().st_size > 0


def test_34_end_to_end_taxonomy_validation(seeded_conn):
    issues = run_all_validations(seeded_conn, persist=True)
    errors = [i for i in issues if i.severity == "ERROR"]
    assert errors == []


def test_35_all_19_tables_exist(seeded_conn):
    tables = {
        r[0]
        for r in seeded_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    expected = {
        "concept_schemes", "concepts", "concept_labels", "concept_definitions",
        "concept_relationships", "concept_versions", "legal_sources",
        "legal_source_references", "legal_provision_references", "concept_provenance",
        "taxonomy_mappings", "metadata_taxonomy_links", "annotation_taxonomy_links",
        "taxonomy_reviews", "taxonomy_change_requests", "taxonomy_validation_results",
        "taxonomy_import_batches", "taxonomy_export_batches", "taxonomy_audit_logs",
    }
    assert expected.issubset(tables)
