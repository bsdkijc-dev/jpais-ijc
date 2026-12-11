"""Source reference and field-level provenance validation."""

from typing import Any, Dict, List


def validate_record_sources(
    record: Dict[str, Any],
    require_source_url: bool = True,
    require_source_hash: bool = True,
    require_field_provenance: bool = True,
) -> List[str]:
    errors: List[str] = []
    prov = record.get("provenance", {})

    if require_source_url and not prov.get("source_url"):
        errors.append("Missing provenance.source_url")
    if require_source_hash and not prov.get("source_hash"):
        errors.append("Missing provenance.source_hash")

    if require_field_provenance:
        fps = record.get("field_provenance", [])
        if not fps:
            errors.append("Missing field_provenance entries")
        else:
            for idx, fp in enumerate(fps):
                if not fp.get("source_document_id"):
                    errors.append(f"field_provenance[{idx}] missing source_document_id")
                if not fp.get("extraction_method"):
                    errors.append(f"field_provenance[{idx}] missing extraction_method")
    return errors
