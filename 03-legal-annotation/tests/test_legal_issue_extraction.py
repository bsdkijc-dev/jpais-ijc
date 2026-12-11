"""Tests 15-16: unknown legal issue classification and domain-specific ontology compatibility."""

from __future__ import annotations

from pathlib import Path

import yaml

from extraction.legal_issue_extractor import extract_legal_issues
from extraction.passage_segmenter import segment_passages


def test_unknown_legal_issue_classified_as_other() -> None:
    text = (
        "TENTANG PERTIMBANGAN HUKUM\n"
        "Menimbang, bahwa pokok perkara ini menyangkut isu hukum baru yang tidak terklasifikasi.\n"
    )
    passages = segment_passages(text, document_id="SYN-DOC-2", judgment_id="SYN-JDG-2")
    issues = extract_legal_issues(passages)
    assert len(issues) == 1
    assert issues[0]["issue_category"] == "OTHER"


def test_domain_specific_ontology_compatibility() -> None:
    ont_path = Path(__file__).resolve().parent.parent / "ontology" / "annotation_classes.yaml"
    data = yaml.safe_load(ont_path.read_text(encoding="utf-8"))
    domains = data["jurisdiction_domains"]
    expected_domains = {
        "GENERAL_CRIMINAL",
        "GENERAL_CIVIL",
        "RELIGIOUS_COURT",
        "ADMINISTRATIVE_COURT",
        "MILITARY_COURT",
        "TAX_COURT",
        "COMMERCIAL_COMPETITION",
        "CONSTITUTIONAL_COURT",
    }
    assert expected_domains.issubset(set(domains.keys()))
