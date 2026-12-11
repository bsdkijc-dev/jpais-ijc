"""Explicit import mapping definitions and validation for CSV/Excel migration."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from normalisation.normalise_case_numbers import normalise_case_number
from normalisation.normalise_case_types import normalise_case_type
from normalisation.normalise_court_names import normalise_court_name
from normalisation.normalise_dates import normalise_date

VALID_MAPPING_TYPES = {
    "DIRECT",
    "RENAME",
    "DETERMINISTIC_NORM",
    "REFERENCE_TABLE",
    "MANUAL_REVIEW",
    "REJECTED",
}


@dataclass(frozen=True)
class FieldMappingRule:
    source_column: str
    canonical_path: str
    mapping_type: str  # DIRECT, RENAME, DETERMINISTIC_NORM, REFERENCE_TABLE, MANUAL_REVIEW, REJECTED
    approved: bool = True
    notes: str = ""


@dataclass
class MappingValidationResult:
    is_valid: bool
    errors: List[str]
    rejected_columns: List[str]
    manual_review_columns: List[str]


def validate_import_mapping(rules: List[FieldMappingRule]) -> MappingValidationResult:
    """Validate mapping rules before executing any import."""
    errors: List[str] = []
    rejected: List[str] = []
    manual: List[str] = []
    seen_targets: Dict[str, List[str]] = {}

    for rule in rules:
        if rule.mapping_type not in VALID_MAPPING_TYPES:
            errors.append(f"Invalid mapping_type '{rule.mapping_type}' for column '{rule.source_column}'")
            continue
        if rule.mapping_type == "REJECTED":
            rejected.append(rule.source_column)
            continue
        if rule.mapping_type == "MANUAL_REVIEW":
            manual.append(rule.source_column)
            if not rule.approved:
                errors.append(f"Unapproved MANUAL_REVIEW mapping for '{rule.source_column}'")
        if not rule.canonical_path:
            errors.append(f"Missing canonical_path for column '{rule.source_column}'")
        else:
            seen_targets.setdefault(rule.canonical_path, []).append(rule.source_column)

    for target, cols in seen_targets.items():
        if len(cols) > 1:
            errors.append(
                f"Ambiguous merge detected: multiple source columns {cols} map to '{target}' without explicit disambiguation"
            )

    return MappingValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        rejected_columns=rejected,
        manual_review_columns=manual,
    )


def apply_mapping_to_row(row: Dict[str, Any], rules: List[FieldMappingRule]) -> Dict[str, Any]:
    """Apply validated mapping rules to a single legacy row."""
    mapped: Dict[str, Any] = {}
    for rule in rules:
        if rule.mapping_type == "REJECTED":
            continue
        raw_val = row.get(rule.source_column)
        if raw_val is None or str(raw_val).strip() == "":
            continue

        val_str = str(raw_val).strip()
        if rule.mapping_type == "DETERMINISTIC_NORM":
            if rule.canonical_path == "case_information.case_number_original":
                res = normalise_case_number(val_str)
                mapped["case_information.case_number_original"] = res.original
                mapped["case_information.case_number_normalised"] = res.normalised
            elif rule.canonical_path == "decision_information.judgment_date_original":
                res = normalise_date(val_str)
                mapped["decision_information.judgment_date_original"] = res.original
                mapped["decision_information.judgment_date"] = res.iso_date
            elif rule.canonical_path == "court_information.court_name_original":
                res = normalise_court_name(val_str)
                mapped["court_information.court_name_original"] = res.original
                mapped["court_information.court_name_normalised"] = res.normalised_name
                mapped["court_information.court_level"] = res.court_level
                mapped["court_information.jurisdiction"] = res.jurisdiction
            elif rule.canonical_path == "case_information.case_type_original":
                res = normalise_case_type(val_str)
                mapped["case_information.case_type_original"] = res.original
                mapped["case_information.case_type_normalised"] = res.normalised
                mapped["case_information.case_category"] = res.case_category
            else:
                mapped[rule.canonical_path] = val_str
        else:
            mapped[rule.canonical_path] = val_str
    return mapped
