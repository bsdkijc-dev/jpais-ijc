"""Tests 46-50: Citation Validation & Output Quality Control."""
from answer_engine.citation_validator import validate_citations
from answer_engine.output_validator import validate_output


def test_46_citation_validation_passes_for_grounded_response(orchestrator):
    res = orchestrator.retrieve("wanprestasi kontrak pengadaan 2018", top_k=5)
    cit = res["answer_record"]["citation_validation"]
    assert cit["valid"] is True
    assert cit["citation_validity_rate"] == 1.0


def test_47_broken_citation_detected(memory_manager):
    draft = {
        "verified_source_statements": [
            {
                "statement": "Fake statement",
                "memory_id": "JPAIS-MEM-999999",
                "source_document_id": "DOC-FAKE",
                "source_hash": "deadbeef",
            }
        ]
    }
    cit = validate_citations(memory_manager, draft)
    assert cit["valid"] is False
    assert len(cit["broken_citations"]) == 1


def test_48_hash_mismatch_detected(memory_manager):
    draft = {
        "verified_source_statements": [
            {
                "statement": "Tampered hash",
                "memory_id": "JPAIS-MEM-000001",
                "source_document_id": "DOC-SYNTH-001",
                "source_hash": "00000000000000000000000000000000",
            }
        ]
    }
    cit = validate_citations(memory_manager, draft)
    assert cit["valid"] is False
    assert len(cit["broken_citations"]) == 1


def test_49_unsupported_statement_without_metadata_detected(memory_manager):
    draft = {"verified_source_statements": [{"statement": "No source attached"}]}
    cit = validate_citations(memory_manager, draft)
    assert cit["valid"] is False
    assert len(cit["unsupported_statements"]) == 1


def test_50_output_validator_blocks_invalid_citations():
    bad_answer = {
        "retrieval_id": "JPAIS-RET-000001",
        "verified_source_statements": [],
        "analytical_synthesis": [],
        "unverified_information": [],
        "information_gaps": [],
        "citation_validation": {"valid": False},
    }
    res = validate_output(bad_answer)
    assert res["passed"] is False
