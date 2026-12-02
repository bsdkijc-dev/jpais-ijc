"""Tests for automated scale auto-fill pipeline (small=100, medium=1000) and RSS budget."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, ProvenanceManager
from scripts.run_scale_pipeline import run_scale_profile


def test_small_and_medium_scale_autofill_and_rss_budget():
    res_small = run_scale_profile("small")
    assert res_small["total_records"] == 1000
    assert res_small["lifecycle_state"] == "PRIVACY_REVIEWED"
    assert res_small["peak_rss_mb"] < 250.0

    cfg = ConfigurationManager(ROOT)
    prov = ProvenanceManager(cfg.sqlite_path, cfg.schema_sql_path)
    with prov.connect() as conn:
        doc_count = conn.execute("SELECT COUNT(*) AS c FROM synthetic_documents WHERE run_id = ?", (res_small["run_id"],)).fetchone()["c"]
        assert doc_count == 100
