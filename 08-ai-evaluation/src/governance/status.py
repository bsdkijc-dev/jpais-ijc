"""Explicit lifecycle status validation."""

from __future__ import annotations

from src.core.exceptions import GovernanceViolationError
from src.core.models import LifecycleStatus

PUBLIC_RELEASE_STATUSES = {LifecycleStatus.APPROVED_FOR_PUBLIC_RELEASE.value}
INTERNAL_USE_STATUSES = {
    LifecycleStatus.APPROVED_FOR_INTERNAL_USE.value,
    LifecycleStatus.APPROVED_FOR_PUBLIC_RELEASE.value,
}


def validate_lifecycle_status(status: str) -> LifecycleStatus:
    try:
        return LifecycleStatus(status)
    except ValueError as exc:
        raise GovernanceViolationError(f"Invalid lifecycle status: {status!r}") from exc
