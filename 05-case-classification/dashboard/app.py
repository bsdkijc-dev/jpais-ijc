"""Local Streamlit Human Review Dashboard for JPAIS-IJC 05-case-classification."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    import streamlit as st
except ImportError:
    st = None

from src.database import ClassificationDatabase


def main() -> None:
    if st is None:
        print("Streamlit is not installed in this environment. Install streamlit>=1.32 to run the UI.")
        return

    st.set_page_config(page_title="JPAIS-IJC Case Classification Review", layout="wide")
    st.title("JPAIS-IJC 05-Case-Classification — Human Review & Decision Support")
    st.caption(
        "Automated classifications are decision support only (PENDING_HUMAN_REVIEW). "
        "No record becomes VERIFIED without an authorised human decision."
    )

    db = ClassificationDatabase(ROOT / "database" / "classification.sqlite")
    records = db.fetch_classifications()
    st.metric("Total Classification Records", len(records))
    pending = [r for r in records if r["review_status"] in ("PENDING_HUMAN_REVIEW", "NEEDS_SOURCE_REVIEW", "DISPUTED")]
    st.metric("Pending / Needs Review", len(pending))
    st.info("Use the sidebar pages to inspect the Human Review Queue and Evaluation & Bias Diagnostics.")


if __name__ == "__main__":
    main()
