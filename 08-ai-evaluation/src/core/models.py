"""Pydantic data models for evaluation, provenance, governance, and reporting."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class LifecycleStatus(str, Enum):
    DRAFT = "DRAFT"
    PROPOSED = "PROPOSED"
    UNDER_REVIEW = "UNDER_REVIEW"
    NEEDS_CORRECTION = "NEEDS_CORRECTION"
    VERIFIED = "VERIFIED"
    APPROVED_FOR_INTERNAL_USE = "APPROVED_FOR_INTERNAL_USE"
    APPROVED_FOR_PUBLIC_RELEASE = "APPROVED_FOR_PUBLIC_RELEASE"
    REJECTED = "REJECTED"
    SUPERSEDED = "SUPERSEDED"
    WITHDRAWN = "WITHDRAWN"


class RunStatus(str, Enum):
    NOT_RUN = "NOT_RUN"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    INCOMPLETE = "INCOMPLETE"
    NON_REPRODUCIBLE = "NON_REPRODUCIBLE"


class SourceType(str, Enum):
    SYNTHETIC = "SYNTHETIC"
    HUMAN_VERIFIED_PUBLIC = "HUMAN_VERIFIED_PUBLIC"
    APPROVED_INTERNAL = "APPROVED_INTERNAL"
    AI_CANDIDATE = "AI_CANDIDATE"


class ErrorSeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class EvaluationErrorItem(BaseModel):
    category_code: str
    domain: str
    severity: ErrorSeverity
    message: str
    record_id: Optional[str] = None
    source_reference: Optional[str] = None


class DomainEvaluationResult(BaseModel):
    domain: str
    is_synthetic: bool = True
    metrics: dict[str, float] = Field(default_factory=dict)
    details: dict[str, Any] = Field(default_factory=dict)
    errors: list[EvaluationErrorItem] = Field(default_factory=list)
    provenance: dict[str, Any] = Field(default_factory=dict)
    summary: str = ""
    status: str = "COMPLETED"
