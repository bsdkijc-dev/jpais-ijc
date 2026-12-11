"""Tests 9, 10, 11, 12, 21: AI status enforcement, human verification, corrections, versions, assignments."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from annotation.annotation_validator import validate_annotation
from database.models import AnnotationDatabase
from services.version_service import VersionService
from verification.human_review import HumanReviewService
from verification.review_queue import ReviewQueue


EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_annotation.json"


def test_ai_suggestion_cannot_be_verified_without_human() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    bad = copy.deepcopy(record)
    bad["origin"] = "AI_SUGGESTED"
    bad["review_status"] = "VERIFIED"
    ok, errors = validate_annotation(bad)
    assert ok is False
    assert any("cannot hold verified status" in e for e in errors)


def test_ai_process_blocked_from_human_review(memory_db: AnnotationDatabase) -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    svc = HumanReviewService(memory_db)
    with pytest.raises(PermissionError):
        svc.submit_review(
            record,
            reviewer_id="AI_SELF_CHECKER",
            reviewer_role="LEGAL_ANNOTATOR",
            decision_action="CONFIRM",
            review_rationale="Attempted self-approval",
        )


def test_human_correction_preserves_original_and_version_history(memory_db: AnnotationDatabase) -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    memory_db.save_annotation(record)
    vsvc = VersionService(memory_db)
    vsvc.record_version(record["annotation_id"], None, record, "SYSTEM", "Initial candidate")

    hsvc = HumanReviewService(memory_db, vsvc)
    res = hsvc.submit_review(
        record,
        reviewer_id="REV-HUMAN-01",
        reviewer_role="SENIOR_REVIEWER",
        decision_action="CORRECT",
        review_rationale="Clarified breach obligation label.",
        corrected_content={"label": "BREACH_OF_DELIVERY_OBLIGATION"},
    )
    updated = res["annotation"]
    assert updated["review_status"] == "VERIFIED_WITH_CORRECTIONS"
    assert updated["origin"] == "HUMAN_CORRECTED"
    assert updated["original_candidate_output"]["content"]["label"] == "BREACH_OF_OBLIGATION"
    assert updated["content"]["label"] == "BREACH_OF_DELIVERY_OBLIGATION"

    history = vsvc.get_history(record["annotation_id"])
    assert len(history) == 2
    assert history[0]["version_number"] == 1
    assert history[1]["version_number"] == 2


def test_reviewer_assignment_validation(memory_db: AnnotationDatabase) -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    memory_db.save_annotation(record)
    q = ReviewQueue(memory_db)
    with pytest.raises(PermissionError):
        q.assign_reviewer(annotation_id=record["annotation_id"], reviewer_id="AI_AGENT_04")
    with pytest.raises(ValueError):
        q.assign_reviewer(
            annotation_id=record["annotation_id"],
            reviewer_id="REV-01",
            reviewer_role="INVALID_ROLE",
        )

    asg = q.assign_reviewer(
        annotation_id=record["annotation_id"],
        reviewer_id="REV-HUMAN-01",
        reviewer_role="LEGAL_ANNOTATOR",
        assignment_mode="INDEPENDENT_ANNOTATION",
    )
    assert asg["status"] == "ASSIGNED"
