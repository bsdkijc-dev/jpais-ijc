"""Tests for Agent 005 (04-legal-taxonomy) integration and crosswalk."""

from __future__ import annotations

from pathlib import Path

from src.classification_engine import ClassificationEngine
from src.taxonomy_resolver import TaxonomyResolver

AGENT_005_JSON = (
    Path(__file__).resolve().parent.parent.parent
    / "04-legal-taxonomy"
    / "data"
    / "exports"
    / "taxonomy.json"
)


def test_agent005_auto_discovery_and_load():
    if not AGENT_005_JSON.exists():
        return
    tax = TaxonomyResolver(auto_discover=True)
    assert tax.agent_005_connected is True
    assert tax.using_compatibility_stub is False
    summary = tax.get_integration_summary()
    assert summary["agent_005_concepts_loaded"] >= 30
    assert summary["mapped_stub_count"] >= 25


def test_agent005_canonical_id_resolution():
    if not AGENT_005_JSON.exists():
        return
    tax = TaxonomyResolver(external_taxonomy_path=AGENT_005_JSON)
    m = tax.resolve("JPAIS-TAX-000001")
    assert m is not None
    assert m.concept_id == "JPAIS-TAX-000001"
    assert m.indonesian_label == "Hukum Pidana"
    assert m.label == "Criminal Law"
    assert m.taxonomy_version == "1.0.0"


def test_agent005_preserves_pending_human_review_status():
    if not AGENT_005_JSON.exists():
        return
    tax = TaxonomyResolver(external_taxonomy_path=AGENT_005_JSON)
    m = tax.resolve("Wanprestasi", dimension="legal_issue")
    assert m is not None
    assert m.concept_id == "JPAIS-TAX-000015"
    assert "PENDING_HUMAN_REVIEW" in m.approval_status
    assert m.approval_status != "APPROVED"


def test_agent005_excludes_synthetic_examples_from_production_pool():
    if not AGENT_005_JSON.exists():
        return
    tax = TaxonomyResolver(external_taxonomy_path=AGENT_005_JSON)
    assert tax.get_concept("JPAIS-TAX-900001") is None


def test_agent005_stub_crosswalk():
    if not AGENT_005_JSON.exists():
        return
    tax = TaxonomyResolver(external_taxonomy_path=AGENT_005_JSON)
    assert tax.resolve_canonical_id("TAX-DOM-CRIMINAL") == "JPAIS-TAX-000001"
    assert tax.resolve_canonical_id("TAX-STG-CASSATION") == "JPAIS-TAX-000023"
    assert tax.resolve_canonical_id("TAX-OUT-ACQUITTAL") == "JPAIS-TAX-000031"


def test_agent005_end_to_end_classification():
    if not AGENT_005_JSON.exists():
        return
    tax = TaxonomyResolver(external_taxonomy_path=AGENT_005_JSON)
    engine = ClassificationEngine(db=None, taxonomy=tax)
    judgment = {
        "judgment_id": "SYN-TEST-A005-001",
        "document_id": "DOC-SYN-A005-001",
        "metadata_id": "META-SYN-A005-001",
        "is_synthetic": True,
        "synthetic_banner": "SYNTHETIC — NOT AN OFFICIAL JUDGMENT",
        "metadata": {
            "court_type": "Pengadilan Negeri",
            "case_type": "Perdata Gugatan",
            "procedural_stage": "Tingkat Pertama",
        },
        "full_text": "Penggugat mengajukan gugatan wanprestasi dengan alat bukti surat dan keterangan saksi.",
        "passages": [
            {
                "passage_id": "P1",
                "page": 1,
                "section": "Duduk Perkara",
                "text": "Penggugat mengajukan gugatan wanprestasi dengan alat bukti surat dan keterangan saksi.",
            }
        ],
    }
    res = engine.classify_judgment(judgment, dry_run=True)
    assert len(res["classifications"]) >= 3
    assert all(r.review_status in ("PENDING_HUMAN_REVIEW", "NEEDS_SOURCE_REVIEW") for r in res["classifications"])
