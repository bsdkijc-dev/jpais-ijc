"""Tests for taxonomy 1.1.0: current law, evidence types, and published exports."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import jsonschema
import pytest
import yaml

from src import __version__
from src.models import ConceptModel, ProvenanceRecord
from src.provenance_validator import validate_provenance
from src.taxonomy_exporter import TaxonomyExporter
from src.taxonomy_manager import TaxonomyManager

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORTS = BASE_DIR / "data" / "exports"


def _schema(name: str) -> dict:
    return json.loads((BASE_DIR / "schemas" / name).read_text(encoding="utf-8"))


def test_36_versions_agree():
    assert __version__ == (BASE_DIR / "VERSION").read_text(encoding="utf-8").strip() == "1.1.0"


def test_37_no_concept_cites_a_repealed_source(seeded_conn):
    assert not [i for i in validate_provenance(seeded_conn) if i.code == "REPEALED_LEGAL_SOURCE"]


def test_38_repealed_source_is_reported(seeded_conn):
    TaxonomyManager(seeded_conn).create_concept(ConceptModel(
        concept_id="JPAIS-TAX-000300",
        scheme_id="JPAIS-SCHEME-EVIDENCE-TYPE",
        preferred_label="Petunjuk",
        definition="Uji sumber yang dicabut.",
        domain="criminal",
        concept_type="EVIDENCE_TYPE",
        source_references=["JPAIS-SRC-0003"],
        provenance=[ProvenanceRecord(source_id="JPAIS-SRC-0003")],
    ))
    hits = [i for i in validate_provenance(seeded_conn) if i.code == "REPEALED_LEGAL_SOURCE"]
    assert [i.concept_id for i in hits] == ["JPAIS-TAX-000300"]
    assert "JPAIS-SRC-0009" in hits[0].message


def test_39_evidence_types_cover_pasal_235_letters_a_to_h(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    children = mgr.get_concept("JPAIS-TAX-000025").narrower_concept_ids
    letters = {
        ref[-1]
        for cid in children
        for ref in mgr.get_concept(cid).legal_provision_references
        if ref.startswith("JPAIS-SRC-0009: Pasal 235 ayat (1) huruf ")
    }
    assert letters == set("abcdefgh")


def test_40_provisions_belong_to_cited_sources(seeded_conn):
    for c in TaxonomyManager(seeded_conn).list_concepts():
        for ref in c.legal_provision_references:
            assert ref.split(":")[0] in c.source_references, c.concept_id


def test_41_every_concept_is_still_pending_review(seeded_conn):
    assert {c.review_status for c in TaxonomyManager(seeded_conn).list_concepts()} == {"PENDING_HUMAN_REVIEW"}


def test_42_concepts_and_sources_follow_the_schemas(seeded_conn):
    schema = _schema("concept.schema.json")
    for c in TaxonomyManager(seeded_conn).list_concepts():
        jsonschema.validate(c.model_dump(), schema)
    registry = yaml.safe_load((BASE_DIR / "sources" / "source-registry.yaml").read_text(encoding="utf-8"))
    for s in registry["sources"]:
        jsonschema.validate(s, _schema("legal-reference.schema.json"))


@pytest.mark.parametrize("name", ["json", "yaml", "csv", "jsonld", "turtle", "legal_sources"])
def test_43_published_exports_match_the_seeds(seeded_conn, tmp_path: Path, name: str):
    filename = {"turtle": "taxonomy.ttl", "legal_sources": "legal_sources.csv"}.get(name, f"taxonomy.{name}")
    out = getattr(TaxonomyExporter(seeded_conn), f"export_{name}")(tmp_path / filename)

    def lines(path: Path) -> list[str]:
        return [x for x in path.read_text(encoding="utf-8").splitlines() if "exported_at" not in x]

    assert lines(out) == lines(EXPORTS / filename)


def test_44_change_list_matches_the_data(seeded_conn):
    mgr = TaxonomyManager(seeded_conn)
    with (BASE_DIR / "reports" / "changes-1.0.0-to-1.1.0.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert sum(r["change"] == "ADDED" for r in rows) == 5
    for r in rows:
        concept = mgr.get_concept(r["concept_id"])
        assert concept is not None
        if r["change"] == "CHANGED":
            value = getattr(concept, r["field"])
            assert ("; ".join(value) if isinstance(value, list) else str(value or "")) == r["new_value"]
