"""6.1 Corpus Quality Evaluator."""

from __future__ import annotations

from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator


class CorpusQualityEvaluator(BaseEvaluator):
    domain = "corpus"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("Corpus evaluator expects a list of document records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        total = len(data)
        valid_docs = 0
        invalid_docs = 0
        duplicates = 0
        missing_meta = 0
        unresolved_privacy = 0
        prov_complete = 0
        errors: list[EvaluationErrorItem] = []

        for doc in data:
            doc_id = doc.get("doc_id", "UNKNOWN")
            hash_ok = bool(doc.get("actual_sha256")) and doc.get("declared_sha256") == doc.get("actual_sha256")
            readable = bool(doc.get("pdf_readable"))
            if doc.get("is_duplicate"):
                duplicates += 1
                errors.append(
                    EvaluationErrorItem(
                        category_code="CORPUS_DUPLICATE_DOCUMENT",
                        domain=self.domain,
                        severity=ErrorSeverity.MEDIUM,
                        message=f"Duplicate document detected: {doc_id}",
                        record_id=doc_id,
                        source_reference=source_reference,
                    )
                )
            if not doc.get("metadata_complete"):
                missing_meta += 1
            if doc.get("privacy_status") not in ("CLEAR", "SYNTHETIC_SAFE"):
                unresolved_privacy += 1
            if doc.get("provenance_complete"):
                prov_complete += 1
            else:
                errors.append(
                    EvaluationErrorItem(
                        category_code="CORPUS_MISSING_PROVENANCE",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Incomplete provenance for {doc_id}",
                        record_id=doc_id,
                        source_reference=source_reference,
                    )
                )

            if readable and hash_ok:
                valid_docs += 1
            else:
                invalid_docs += 1
                errors.append(
                    EvaluationErrorItem(
                        category_code="CORPUS_INTEGRITY_FAILURE",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Document {doc_id} failed readability ({readable}) or SHA-256 check ({hash_ok}).",
                        record_id=doc_id,
                        source_reference=source_reference,
                    )
                )

        metrics = {
            "total_documents": float(total),
            "valid_documents": float(valid_docs),
            "invalid_documents": float(invalid_docs),
            "valid_document_rate": round(valid_docs / total, 4) if total else 0.0,
            "duplicate_candidates": float(duplicates),
            "missing_metadata_count": float(missing_meta),
            "unresolved_privacy_flags": float(unresolved_privacy),
            "provenance_coverage": round(prov_complete / total, 4) if total else 0.0,
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"note": "Technical PDF validity does not establish legal authenticity."},
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {total} corpus documents: {valid_docs} valid, {invalid_docs} invalid, {duplicates} duplicates.",
        )
