"""End-to-end Legal Annotation Pipeline Engine with corpus/privacy gate enforcement."""

from __future__ import annotations

import argparse
import uuid
from typing import Any

from annotation.annotation_merger import detect_duplicates_and_conflicts
from annotation.annotation_normaliser import normalise_candidate
from annotation.annotation_validator import validate_annotation
from database.models import AnnotationDatabase
from extraction.disposition_extractor import extract_dispositions
from extraction.evidence_extractor import extract_evidence
from extraction.fact_extractor import extract_facts
from extraction.legal_issue_extractor import extract_legal_issues
from extraction.party_argument_extractor import extract_party_positions
from extraction.passage_segmenter import segment_passages
from extraction.reasoning_extractor import extract_reasoning
from extraction.statutory_reference_extractor import extract_legal_references
from services.provenance_service import build_source_evidence
from services.version_service import VersionService


class EligibilityGateError(PermissionError):
    """Raised when a document fails corpus eligibility or privacy screening."""


class AnnotationEngine:
    """Transforms eligible judgments + verified metadata into candidate annotations."""

    def __init__(self, db: AnnotationDatabase | None = None) -> None:
        self.db = db or AnnotationDatabase(":memory:")
        self.version_service = VersionService(self.db)

    def check_gates(self, metadata: dict[str, Any]) -> None:
        elig = metadata.get("eligibility_status")
        priv = metadata.get("privacy_screening_status")
        if elig != "ELIGIBLE":
            raise EligibilityGateError(f"Document blocked: eligibility_status={elig!r} (must be 'ELIGIBLE').")
        if priv not in ("CLEARED", "SYNTHETIC_SAFE"):
            raise EligibilityGateError(
                f"Document blocked: privacy_screening_status={priv!r} (must be 'CLEARED' or 'SYNTHETIC_SAFE')."
            )

    def annotate_judgment(
        self,
        *,
        judgment_text: str,
        metadata: dict[str, Any],
        project_id: str = "PRJ-SYNTHETIC-001",
    ) -> dict[str, Any]:
        self.check_gates(metadata)

        judgment_id = metadata["judgment_id"]
        document_id = metadata["document_id"]
        domain = metadata.get("jurisdiction_domain", "GENERAL_CIVIL")
        classification = metadata.get("classification", "S0_SYNTHETIC")
        ocr_status = metadata.get("ocr_status", "NATIVE_TEXT")

        self.db.save_project(project_id, f"JPAIS-IJC Annotation ({domain})", domain, classification)
        task_id = f"TSK-{judgment_id}-{uuid.uuid4().hex[:6].upper()}"
        self.db.save_task(
            task_id,
            project_id,
            judgment_id,
            document_id,
            metadata["eligibility_status"],
            metadata["privacy_screening_status"],
        )

        passages = segment_passages(
            judgment_text,
            document_id=document_id,
            judgment_id=judgment_id,
            ocr_status=ocr_status,
        )
        for p in passages:
            self.db.save_passage(p)

        raw_candidates: list[dict[str, Any]] = []

        # Case identification anchor from Agent 003 verified metadata
        if passages:
            raw_candidates.append(
                {
                    "annotation_type": "CASE_IDENTIFICATION",
                    "semantic_category": "CASE_IDENTIFICATION",
                    "label": metadata.get("case_number", judgment_id),
                    "description": (
                        f"Verified metadata anchor: court={metadata.get('court')}, "
                        f"case_type={metadata.get('case_type')}, date={metadata.get('judgment_date')}"
                    ),
                    "confidence": 0.96,
                    "confidence_basis": "Verified metadata from Agent 003",
                    "source_evidence": [passages[0]],
                }
            )

        raw_candidates.extend(extract_party_positions(passages))
        raw_candidates.extend(extract_facts(passages))
        raw_candidates.extend(extract_evidence(passages))
        raw_candidates.extend(extract_legal_issues(passages))
        raw_candidates.extend(extract_legal_references(passages))
        raw_candidates.extend(extract_reasoning(passages))
        raw_candidates.extend(extract_dispositions(passages))

        normalised: list[dict[str, Any]] = []
        validation_failures: list[dict[str, Any]] = []

        for raw in raw_candidates:
            rec = normalise_candidate(
                raw,
                judgment_id=judgment_id,
                jurisdiction_domain=domain,
                classification=classification,
                origin="RULE_BASED_EXTRACTED",
            )
            ok, errs = validate_annotation(rec, full_document_text=judgment_text)
            if ok:
                self.db.save_annotation(rec, task_id=task_id, actor_id="ANNOTATION_ENGINE_V1")
                self.version_service.record_version(
                    rec["annotation_id"],
                    previous_payload=None,
                    new_payload=rec,
                    changed_by="ANNOTATION_ENGINE_V1",
                    change_reason="Initial candidate extraction",
                )
                normalised.append(rec)
            else:
                validation_failures.append({"annotation_id": rec["annotation_id"], "errors": errs})

        merge_check = detect_duplicates_and_conflicts(normalised)
        return {
            "judgment_id": judgment_id,
            "document_id": document_id,
            "passages_count": len(passages),
            "annotations": normalised,
            "validation_failures": validation_failures,
            "duplicates": merge_check["duplicates"],
            "conflicts": merge_check["conflicts"],
        }


def build_synthetic_judgment_sample() -> tuple[str, dict[str, Any]]:
    text = (
        "[PAGE 1]\n"
        "PUTUSAN\n"
        "Nomor 999/Pdt.G/2026/PN.Jkt.Syn (DOKUMEN SINTETIS S0)\n\n"
        "TENTANG DUDUK PERKARA\n"
        "Penggugat mendalilkan bahwa Tergugat telah melakukan wanprestasi atas perjanjian pasokan sintetis.\n"
        "Tergugat membantah dalil Penggugat dan memohon agar Majelis Hakim menolak gugatan.\n\n"
        "[PAGE 2]\n"
        "PEMBUKTIAN\n"
        "Penggugat mengajukan Bukti P-1 berupa fotokopi perjanjian pasokan sintetis.\n"
        "Keterangan saksi Budi Santoso (fiktif) menyatakan pengiriman terlambat 14 hari.\n\n"
        "[PAGE 3]\n"
        "TENTANG PERTIMBANGAN HUKUM\n"
        "Menimbang, bahwa pokok sengketa adalah dugaan wanprestasi perjanjian pasokan.\n"
        "Menimbang, bahwa berdasarkan Bukti P-1 yang sah menurut hukum, terbukti bahwa Tergugat terlambat memenuhi prestasi.\n"
        "Menimbang, bahwa Majelis Hakim berpendapat Tergugat memenuhi unsur wanprestasi berdasarkan Pasal 1243 KUHPerdata.\n\n"
        "MENGADILI\n"
        "1. Mengabulkan gugatan Penggugat untuk sebagian.\n"
        "2. Menghukum Tergugat membayar ganti rugi sintetis sebesar Rp 10.000.000.\n"
    )
    metadata = {
        "judgment_id": "SYNTHETIC-JDG-2026-001",
        "document_id": "SYNTHETIC-DOC-2026-001",
        "court": "Pengadilan Negeri Jakarta Sintetis",
        "case_number": "999/Pdt.G/2026/PN.Jkt.Syn",
        "case_type": "PERDATA_GUGATAN",
        "procedural_stage": "FIRST_INSTANCE",
        "judgment_date": "2026-10-15",
        "jurisdiction_domain": "GENERAL_CIVIL",
        "classification": "S0_SYNTHETIC",
        "eligibility_status": "ELIGIBLE",
        "privacy_screening_status": "SYNTHETIC_SAFE",
        "ocr_status": "NATIVE_TEXT",
    }
    return text, metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="JPAIS-IJC Legal Annotation Engine")
    parser.add_argument("--run-synthetic-demo", action="store_true", help="Run end-to-end synthetic demo")
    args = parser.parse_args()
    if args.run_synthetic_demo:
        engine = AnnotationEngine()
        txt, meta = build_synthetic_judgment_sample()
        res = engine.annotate_judgment(judgment_text=txt, metadata=meta)
        print(
            f"Synthetic demo complete: {res['passages_count']} passages, "
            f"{len(res['annotations'])} valid candidate annotations, "
            f"{len(res['validation_failures'])} validation failures."
        )
