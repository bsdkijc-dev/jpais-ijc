"""Field completeness assessment utility."""

from typing import Any, Dict, List

CORE_METADATA_FIELDS = [
    ("court_information", "court_name_normalised"),
    ("case_information", "case_number_normalised"),
    ("case_information", "case_type_normalised"),
    ("decision_information", "judgment_date"),
    ("document_information", "source_document_hash"),
    ("provenance", "source_url"),
]


def compute_field_completeness(record: Dict[str, Any]) -> Dict[str, Any]:
    present: List[str] = []
    missing: List[str] = []
    for section, key in CORE_METADATA_FIELDS:
        val = record.get(section, {}).get(key)
        if val is not None and val != "" and val != "UNMAPPED":
            present.append(f"{section}.{key}")
        else:
            missing.append(f"{section}.{key}")
    ratio = round(len(present) / len(CORE_METADATA_FIELDS), 4)
    return {
        "completeness_ratio": ratio,
        "present_fields": present,
        "missing_fields": missing,
    }
