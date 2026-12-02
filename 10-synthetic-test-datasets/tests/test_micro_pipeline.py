"""Automated tests for JPAIS-IJC Micro-Agent 011 (Phases 2-4 & Release Gate)."""

import json
from pathlib import Path
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, SeedManager, ProvenanceManager
from src.generators import EconomicJusticeFactory
from src.validators import S0Validator
from scripts.run_micro_pipeline import run_profile
from scripts.record_human_approval import record_approval
from scripts.release_push import run_gated_release


def test_config_profiles():
    cfg = ConfigurationManager(ROOT)
    assert cfg.get_profile_count("micro") == 10
    assert cfg.get_profile_count("small") == 100
    assert cfg.get_profile_count("medium") == 1000
    assert cfg.get_profile_count("large") == 10000
    assert cfg.chunk_size == 500
    assert cfg.min_disk_multiplier == 5


def test_deterministic_generation():
    cfg = ConfigurationManager(ROOT)
    f1 = EconomicJusticeFactory(SeedManager(12345), cfg.raw["economic_justice_tracks"])
    f2 = EconomicJusticeFactory(SeedManager(12345), cfg.raw["economic_justice_tracks"])
    d1 = f1.generate_all_domains(10)
    d2 = f2.generate_all_domains(10)
    assert json.dumps(d1, sort_keys=True) == json.dumps(d2, sort_keys=True)


def test_micro_pipeline_end_to_end():
    manifest = run_profile("micro")
    assert manifest["classification"] == "S0_SYNTHETIC"
    assert manifest["lifecycle_state"] == "PRIVACY_REVIEWED"
    assert manifest["validation_status"] == "PASSED_STRICT"
    assert sum(manifest["record_counts"].values()) == 100
    assert len(manifest["files"]) == 10
    for f in manifest["files"]:
        assert len(f["sha256"]) == 64
        assert f["records"] == 10


def test_sqlite_22_tables_and_release_gate():
    cfg = ConfigurationManager(ROOT)
    prov = ProvenanceManager(cfg.sqlite_path, cfg.schema_sql_path)
    with prov.connect() as conn:
        tables = {
            r["name"]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
    expected_tables = {
        "generation_runs", "dataset_manifests", "synthetic_documents", "synthetic_metadata",
        "synthetic_annotations", "synthetic_taxonomy", "synthetic_classifications",
        "synthetic_graph_nodes", "synthetic_graph_relationships", "synthetic_memory_records",
        "synthetic_queries", "synthetic_relevance_labels", "synthetic_answer_claims",
        "synthetic_provenance", "synthetic_edge_cases", "dataset_validation_runs",
        "dataset_validation_errors", "dataset_hashes", "dataset_exports",
        "dataset_release_reviews", "human_approvals", "audit_logs",
    }
    assert expected_tables.issubset(tables)
    allowed, msg = prov.can_release_externally("RUN-MICRO-20261202")
    assert allowed is False
    assert "PENDING" in msg


def test_strict_validator_blocks_pii_leak():
    validator = S0Validator(ROOT / "schemas")
    issues = validator.check_pii_and_law_leaks("NIK 3174012345678901 phone 081234567890 email user@gmail.com")
    assert "PII_NIK_PATTERN_DETECTED" in issues
    assert "PII_PHONE_PATTERN_DETECTED" in issues
    assert any(i.startswith("NON_RESERVED_EMAIL_DOMAIN") for i in issues)


def test_release_push_blocked_until_approved_and_passes_dry_run_when_approved():
    with pytest.raises(PermissionError):
        run_gated_release("RUN-MICRO-20261202", "micro", ["github", "kaggle"], execute=False)

    # Test approval flow on an isolated test run_id
    test_manifest = run_profile("micro", seed_override=99999)
    test_run_id = test_manifest["run_id"]
    record_approval(test_run_id, "test_reviewer", "APPROVED", "GITHUB_BSDKIJC_DEV", "Unit test approval")
    res = run_gated_release(test_run_id, "micro", ["github", "kaggle"], execute=False)
    assert res["gate_status"] == "PASSED"
    assert res["hashes_verified"] is True

    # Restore default micro manifest & run state cleanly
    run_profile("micro")
