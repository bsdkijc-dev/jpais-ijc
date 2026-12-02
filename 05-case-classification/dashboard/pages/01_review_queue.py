"""Human Review Queue page for inspecting evidence, taxonomy concepts, and recording decisions."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    import streamlit as st
except ImportError:
    st = None

from src.database import ClassificationDatabase
from src.review_manager import ReviewManager
from src.taxonomy_resolver import TaxonomyResolver


def render() -> None:
    if st is None:
        return
    st.header("Human Review Queue")
    reviewer_id = st.text_input("Authorised Reviewer ID (required; never auto-filled)", value="")
    db = ClassificationDatabase(ROOT / "database" / "classification.sqlite")
    rm = ReviewManager(db)
    tax = TaxonomyResolver()
    queue = rm.get_pending_queue()

    if not queue:
        st.success("No pending classifications in the review queue.")
        return

    selected_id = st.selectbox("Select Classification Record", [r["classification_id"] for r in queue])
    rec = next(r for r in queue if r["classification_id"] == selected_id)
    concept = tax.get_concept(rec["taxonomy_concept_id"]) or {}

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Proposed Classification")
        st.write(f"**Judgment:** `{rec['judgment_id']}`")
        st.write(f"**Dimension:** `{rec['classification_dimension']}`")
        st.write(f"**Proposed Label:** {rec['predicted_label']} (`{rec['taxonomy_concept_id']}`)")
        st.write(f"**Method:** `{rec['classification_method']}` | **Score:** `{rec['confidence_score']}` (`{rec['confidence_type']}`)")
        st.write(f"**Explanation:** {rec['explanation']}")
    with col2:
        st.subheader("Taxonomy Definition")
        st.json(concept)

    decision = st.selectbox(
        "Review Decision",
        ["ACCEPT", "CORRECT", "REJECT", "DISPUTE", "REQUEST_SOURCE_REVIEW", "REQUEST_TAXONOMY_REVIEW"],
    )
    corrected_cid = st.text_input("Corrected Concept ID (for CORRECT)", value="")
    corrected_lbl = st.text_input("Corrected Label (for CORRECT)", value="")
    rationale = st.text_area("Reviewer Rationale (required for CORRECT/REJECT/DISPUTE)")

    if st.button("Submit Decision"):
        try:
            res = rm.submit_decision(
                classification_id=selected_id,
                reviewer_id=reviewer_id,
                decision=decision,
                rationale=rationale,
                corrected_taxonomy_concept_id=corrected_cid or None,
                corrected_label=corrected_lbl or None,
            )
            st.success(f"Recorded {res['decision']} -> {res['resulting_status']} (v{res['new_version']})")
        except Exception as exc:
            st.error(str(exc))


if __name__ == "__main__":
    render()
