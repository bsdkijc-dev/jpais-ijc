"""Case number validation utilities."""

from typing import Any, Dict, List

from normalisation.normalise_case_numbers import normalise_case_number


def validate_record_case_numbers(record: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    case_info = record.get("case_information", {})
    orig = case_info.get("case_number_original")
    norm = case_info.get("case_number_normalised")

    if orig is not None:
        res = normalise_case_number(orig)
        if not res.is_valid_format:
            errors.append(f"Invalid case_number_original format: {orig}")
        elif norm is not None and norm != res.normalised:
            errors.append(f"case_number_normalised '{norm}' does not match deterministic normalisation '{res.normalised}'")
    return errors
