"""Local Streamlit Human Verification & Legal Annotation Console."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from annotation.annotation_engine import AnnotationEngine, build_synthetic_judgment_sample
from database.models import AnnotationDatabase
from services.quality_service import evaluate_annotation_quality
from verification.human_review import HumanReviewService
from verification.review_queue import ReviewQueue


st.set_page_config(page_title="JPAIS-IJC Legal Annotation Console", layout="wide")
st.title("JPAIS-IJC — Legal Annotation & Human Verification Console")
st.caption("Visual separation enforced: Candidate (AI/Rule) vs. Human-Verified Annotations | S0_SYNTHETIC Safe Mode")

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "annotations.db"
db = AnnotationDatabase(DB_PATH)

if "demo_loaded" not in st.session_state:
    if not db.list_annotations():
        engine = AnnotationEngine(db)
        txt, meta = build_synthetic_judgment_sample()
        engine.annotate_judgment(judgment_text=txt, metadata=meta)
    st.session_state["demo_loaded"] = True

annotations = db.list_annotations()

tab1, tab2, tab3, tab4 = st.tabs(
    ["1. Project & Review Queue", "2. Source Evidence & Verification", "3. Quality & Agreement", "4. Export Management"]
)

with tab1:
    st.subheader("Annotation Project Overview")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Annotations", len(annotations))
    c2.metric(
        "Pending Human Review",
        sum(1 for a in annotations if a["review_status"] == "PENDING_HUMAN_REVIEW"),
    )
    c3.metric(
        "Human Verified",
        sum(1 for a in annotations if a["review_status"] in ("VERIFIED", "VERIFIED_WITH_CORRECTIONS")),
    )
    queue = ReviewQueue(db).build_queue(annotations)
    st.write(f"Prioritized Review Queue ({len(queue)} items):")
    for item in queue:
        badge = "🤖 CANDIDATE" if item["origin"] in ("AI_SUGGESTED", "RULE_BASED_EXTRACTED") else "✅ HUMAN"
        st.markdown(
            f"- **{badge}** `{item['annotation_id']}` | `{item['annotation_type']}` | "
            f"Conf: `{item['confidence']}` (`{item['confidence_level']}`) | Status: `{item['review_status']}`"
        )

with tab2:
    st.subheader("Candidate Annotation & Source Evidence Viewer")
    if annotations:
        selected_id = st.selectbox("Select Annotation ID", [a["annotation_id"] for a in annotations])
        selected = next(a for a in annotations if a["annotation_id"] == selected_id)
        st.json(json.loads(selected["content_json"]))
        st.write(f"**Origin:** `{selected['origin']}` | **Status:** `{selected['review_status']}`")
        reviewer_id = st.text_input("Reviewer ID", value="REV-HUMAN-01")
        rationale = st.text_area("Review Rationale", value="Verified against verbatim source passage.")
        action = st.selectbox("Decision Action", ["CONFIRM", "REJECT", "FLAG_AMBIGUITY", "MARK_SOURCE_INSUFFICIENT"])
        if st.button("Submit Human Decision"):
            svc = HumanReviewService(db)
            rec = {
                **selected,
                "content": json.loads(selected["content_json"]),
                "source_evidence": [],
            }
            svc.submit_review(
                rec,
                reviewer_id=reviewer_id,
                reviewer_role="LEGAL_ANNOTATOR",
                decision_action=action,
                review_rationale=rationale,
            )
            st.success(f"Decision {action} recorded for {selected_id}.")

with tab3:
    st.subheader("Six-Dimension Quality Metrics")
    parsed = [{**a, "content": json.loads(a["content_json"]), "source_evidence": []} for a in annotations]
    if parsed:
        q = evaluate_annotation_quality(parsed[0]["judgment_id"], parsed)
        st.json(q)

with tab4:
    st.subheader("Controlled Export Tiers")
    st.info("Public exports block RESTRICTED/CONFIDENTIAL records and unverified AI/rule candidates.")
