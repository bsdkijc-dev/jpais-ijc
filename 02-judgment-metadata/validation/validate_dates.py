"""Date validation utilities."""

import datetime as dt
from typing import Any, Dict, List

from normalisation.normalise_dates import normalise_date


def validate_record_dates(record: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    dec = record.get("decision_information", {})
    jdate = dec.get("judgment_date")
    jdate_orig = dec.get("judgment_date_original")

    if jdate is not None:
        try:
            dt.date.fromisoformat(jdate)
        except ValueError:
            errors.append(f"Invalid ISO judgment_date: {jdate}")

    if jdate_orig and jdate is None:
        res = normalise_date(jdate_orig)
        if res.is_ambiguous:
            errors.append(f"Ambiguous judgment_date_original: {jdate_orig} ({res.notes})")
        elif not res.is_valid:
            errors.append(f"Unnormalisable judgment_date_original: {jdate_orig} ({res.notes})")

    return errors
