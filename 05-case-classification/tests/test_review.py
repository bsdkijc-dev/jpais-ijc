"""Tests for human review, correction, rejection, dispute, and reviewer identity enforcement."""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from src.classification_engine import ClassificationEngine
from src.database import ClassificationDatabase
from src.review_manager import ReviewManager

ROOT = Path(__file__).resolve().parent.parent


def _setup_one(tmp_path):
    db = ClassificationDatabase(tmp_path / "rev.sqlite")
    db.initialise()
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    engine = ClassificationEngine(db=db)
    res = engine.classify_judgment(pilot[0], dry_run=False)
    return db, ReviewManager(db), res["classifications"][0].classification_id


def test_24_human_review_accept(tmp_path):
    db, rm, cid = _setup_one(tmp_path)
    out = rm.submit_decision(cid, reviewer_id="REV-HUMAN-01", decision="ACCEPT", rationale="Matches source.")
    assert out["resulting_status"] == "VERIFIED"


def test_25_human_correction_preserves_history(tmp_path):
    db, rm, cid = _setup_one(tmp_path)
    out = rm.submit_decision(
        cid,
        reviewer_id="REV-HUMAN-01",
        decision="CORRECT",
        rationale="Refined to Civil Law for test.",
        corrected_taxonomy_concept_id="TAX-DOM-CIVIL",
        corrected_label="Civil Law",
    )
    assert out["resulting_status"] == "VERIFIED_WITH_CORRECTIONS"
    versions = db.fetch_versions(cid)
    assert len(versions) == 2


def test_26_rejection_handling(tmp_path):
    db, rm, cid = _setup_one(tmp_path)
    out = rm.submit_decision(cid, reviewer_id="REV-HUMAN-02", decision="REJECT", rationale="Insufficient basis.")
    assert out["resulting_status"] == "REJECTED"


def test_27_disputed_classifications(tmp_path):
    db, rm, cid = _setup_one(tmp_path)
    out = rm.submit_decision(cid, reviewer_id="REV-HUMAN-02", decision="DISPUTE", rationale="Panel split.")
    assert out["resulting_status"] == "DISPUTED"


def test_missing_reviewer_identity_rejected(tmp_path):
    db, rm, cid = _setup_one(tmp_path)
    with pytest.raises(ValueError, match="reviewer_id is required"):
        rm.submit_decision(cid, reviewer_id="  ", decision="ACCEPT", rationale="OK")
