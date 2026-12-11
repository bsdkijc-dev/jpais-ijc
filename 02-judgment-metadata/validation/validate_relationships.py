"""Cross-field and relationship validation utilities."""

from typing import Any, Dict, List


def validate_record_relationships(record: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    cls = record.get("classification_and_access", {})
    data_cls = cls.get("data_classification")
    pub_elig = cls.get("publication_eligibility")

    if data_cls == "RESTRICTED" and pub_elig == "ELIGIBLE_PUBLIC":
        errors.append("RESTRICTED record cannot have publication_eligibility='ELIGIBLE_PUBLIC'")
    if data_cls == "SYNTHETIC_DEMO" and pub_elig == "ELIGIBLE_PUBLIC":
        errors.append("SYNTHETIC_DEMO record must use 'SYNTHETIC_ONLY', not 'ELIGIBLE_PUBLIC'")

    return errors
