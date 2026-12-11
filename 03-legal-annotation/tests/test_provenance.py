"""Tests 13, 24: legal reference provenance and OCR uncertainty labelling."""

from __future__ import annotations

from extraction.passage_segmenter import segment_passages
from extraction.statutory_reference_extractor import extract_legal_references


def test_legal_reference_provenance_applied_vs_mentioned() -> None:
    text = (
        "TENTANG DUDUK PERKARA\n"
        "Penggugat menyebut Pasal 1365 KUHPerdata dalam posita.\n\n"
        "TENTANG PERTIMBANGAN HUKUM\n"
        "Majelis Hakim menerapkan Pasal 1243 KUHPerdata berdasarkan fakta persidangan.\n"
    )
    passages = segment_passages(text, document_id="SYN-DOC-4", judgment_id="SYN-JDG-4")
    refs = extract_legal_references(passages)

    mentioned = [r for r in refs if "1365" in r["legislation_name"]]
    applied = [r for r in refs if "1243" in r["legislation_name"]]
    assert len(mentioned) == 1 and mentioned[0]["citation_role"] == "MENTIONED_ONLY" and mentioned[0]["court_relied_upon"] is False
    assert len(applied) == 1 and applied[0]["citation_role"] == "APPLIED" and applied[0]["court_relied_upon"] is True


def test_ocr_uncertainty_labelling() -> None:
    text = "TENTANG PERTIMBANGAN HUKUM\nMenimbang, bahwa dokumen hasil pindaian OCR."
    passages = segment_passages(
        text,
        document_id="SYN-DOC-OCR",
        judgment_id="SYN-JDG-OCR",
        ocr_status="OCR_DERIVED",
    )
    assert len(passages) >= 1
    assert all(p["ocr_status"] == "OCR_DERIVED" for p in passages)
    assert all(p["ocr_uncertainty_note"] is not None for p in passages)
