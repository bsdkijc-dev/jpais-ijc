"""Tests 36-40: Provenance Validation, Hash Integrity & JSON Schema Validation."""
import json
from pathlib import Path

import jsonschema

from context_engine.provenance_checker import check_provenance

ROOT = Path(__file__).resolve().parent.parent


def test_36_provenance_validation_complete(memory_manager):
    recs = memory_manager.list_memory_records()
    res = check_provenance(recs)
    assert res["provenance_complete"] is True
    assert res["completeness_ratio"] == 1.0


def test_37_missing_provenance_detected(memory_manager):
    rec = memory_manager.get_memory_record("JPAIS-MEM-000001")
    rec["provenance"] = []
    res = check_provenance([rec])
    assert res["provenance_complete"] is False
    assert "JPAIS-MEM-000001" in res["missing_provenance_ids"]


def test_38_document_metadata_annotation_taxonomy_graph_refs(memory_manager):
    rec = memory_manager.get_memory_record("JPAIS-MEM-000001")
    assert rec["source_document_id"] == "DOC-SYNTH-001"
    assert rec["source_judgment_id"] == "SYNTH-PUT-001"
    assert rec["source_passage_id"] == "PAS-SYNTH-001-01"
    assert rec["taxonomy_concept_id"] == "TAX-SYNTH-001"
    assert rec["graph_entity_id"] == "NODE-J-001"


def test_39_memory_record_json_schema_valid(memory_manager):
    schema = json.loads((ROOT / "schemas" / "memory-record.schema.json").read_text(encoding="utf-8"))
    rec = memory_manager.get_memory_record("JPAIS-MEM-000001")
    rec.pop("metadata", None)
    jsonschema.validate(instance=rec, schema=schema)


def test_40_retrieval_result_json_schema_valid(orchestrator):
    schema = json.loads((ROOT / "schemas" / "retrieval-result.schema.json").read_text(encoding="utf-8"))
    res = orchestrator.retrieve("wanprestasi kontrak 2018", top_k=5)
    payload = {
        "retrieval_id": res["retrieval_id"],
        "query": res["query"],
        "interpretation": res["interpretation"],
        "retrieval_paths": res["retrieval_paths"],
        "supporting_judgments": res["supporting_judgments"],
        "supporting_provisions": res["supporting_provisions"],
        "supporting_passages": res["supporting_passages"],
        "verification_status": res["verification_status"],
        "limitations": res["limitations"],
        "latency_ms": res["latency_ms"],
    }
    jsonschema.validate(instance=payload, schema=schema)
