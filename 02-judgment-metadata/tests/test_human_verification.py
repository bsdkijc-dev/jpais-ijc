"""Tests for human verification workflow, correction history preservation, and audit log creation."""

import json
from pathlib import Path

from database.models import init_database
from services.metadata_registry import MetadataRegistryService
from services.review_service import FieldReviewAction, ReviewService

EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_judgment_metadata.json"


def test_human_correction_history_and_audit_log(tmp_path):
    db_path = tmp_path / "test_registry.db"
    conn = init_database(db_path)
    reg = MetadataRegistryService(conn)
    rev = ReviewService(conn)

    rec = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    reg.register_record(rec)

    rev.advance_workflow_status(rec["metadata_id"], "SCHEMA_VALIDATED", actor="SYSTEM")
    rev.advance_workflow_status(rec["metadata_id"], "QUALITY_CHECKED", actor="SYSTEM")
    rev.advance_workflow_status(rec["metadata_id"], "PENDING_HUMAN_REVIEW", actor="SYSTEM")

    review_id = rev.submit_human_review(
        metadata_id=rec["metadata_id"],
        reviewer_role="SENIOR_LEGAL_REVIEWER",
        new_status="VERIFIED",
        field_actions=[
            FieldReviewAction(
                field_name="case_number_original",
                action="CORRECT",
                reviewer_value="999/Pdt.G/2024/PN Jkt.Pst (Corrected)",
                evidence="Page 1 header",
                note="Minor punctuation correction",
            )
        ],
        review_notes="Verified with minor correction",
    )
    assert review_id.startswith("REV-")

    # Machine value must NEVER be overwritten
    mf = conn.execute(
        "SELECT machine_value, verified_value, verification_status FROM metadata_fields WHERE metadata_id = ? AND field_name = ?",
        (rec["metadata_id"], "case_number_original"),
    ).fetchone()
    assert json.loads(mf["machine_value"]) == "999/Pdt.G/2024/PN Jkt.Pst"
    assert json.loads(mf["verified_value"]) == "999/Pdt.G/2024/PN Jkt.Pst (Corrected)"
    assert mf["verification_status"] == "HUMAN_VERIFIED"

    # Audit logs must be created
    logs = conn.execute("SELECT action FROM audit_logs").fetchall()
    actions = [r["action"] for r in logs]
    assert "REGISTER_METADATA" in actions
    assert any(a.startswith("HUMAN_REVIEW:") for a in actions)
    conn.close()
