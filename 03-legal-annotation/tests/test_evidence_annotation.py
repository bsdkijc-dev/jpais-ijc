"""Tests for evidence annotation without inferring admission."""

from __future__ import annotations

from extraction.evidence_extractor import extract_evidence
from extraction.passage_segmenter import segment_passages


def test_evidence_not_inferred_as_admitted_without_express_text() -> None:
    text = (
        "PEMBUKTIAN\n"
        "Tergugat mengajukan Bukti T-1 berupa surat pernyataan.\n"
    )
    passages = segment_passages(text, document_id="SYN-DOC-3", judgment_id="SYN-JDG-3")
    ev = extract_evidence(passages)
    assert len(ev) == 1
    assert ev[0]["evidence_type"] == "DOCUMENTARY_EVIDENCE"
    assert ev[0]["judicial_treatment"] == "NOT_ASSESSED"
