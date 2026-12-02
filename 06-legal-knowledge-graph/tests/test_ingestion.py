"""Tests for idempotent ingestion, dry-run mode, batch logging, and manifest approval."""

import json
from pathlib import Path

import pytest
from src.ingestion_pipeline import ingest_dataset, validate_manifest

ROOT_DIR = Path(__file__).resolve().parent.parent


def test_dry_run_does_not_persist(empty_backend):
    dataset_path = ROOT_DIR / "datasets" / "synthetic" / "synthetic_graph_mvp.json"
    res = ingest_dataset(empty_backend, dataset_path, dry_run=True)
    assert res["dry_run"] is True
    assert res["accepted_records"] > 0
    assert len(empty_backend.get_all_nodes()) == 0
    assert len(empty_backend.get_batches()) == 0


def test_idempotent_ingestion(empty_backend):
    dataset_path = ROOT_DIR / "datasets" / "synthetic" / "synthetic_graph_mvp.json"
    ingest_dataset(empty_backend, dataset_path, manifest_id="M-1", dry_run=False)
    n_count_1 = len(empty_backend.get_all_nodes())
    r_count_1 = len(empty_backend.get_all_relationships())

    ingest_dataset(empty_backend, dataset_path, manifest_id="M-2", dry_run=False)
    assert len(empty_backend.get_all_nodes()) == n_count_1
    assert len(empty_backend.get_all_relationships()) == r_count_1
    assert len(empty_backend.get_batches()) == 2


def test_rejected_record_handling(empty_backend, tmp_path):
    bad_file = tmp_path / "bad.json"
    bad_file.write_text(
        json.dumps(
            {
                "nodes": [{"node_type": "UnknownType", "properties": {}}],
                "relationships": [],
            }
        ),
        encoding="utf-8",
    )
    res = ingest_dataset(empty_backend, bad_file, dry_run=False)
    assert res["rejected_records"] == 1
    assert len(res["errors"]) == 1


def test_manifest_requires_human_approval():
    pending_manifest = ROOT_DIR / "datasets" / "manifests" / "example.yaml"
    with pytest.raises(PermissionError, match="human approval required"):
        validate_manifest(pending_manifest, require_human_approval=True)


def test_approved_synthetic_manifest_validates():
    syn_manifest = ROOT_DIR / "datasets" / "manifests" / "synthetic_mvp_manifest.yaml"
    m = validate_manifest(syn_manifest, require_human_approval=True)
    assert m["dataset_classification"] == "S0"
