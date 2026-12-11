"""Local-only Streamlit Human Review Console for JPAIS-IJC 04-legal-taxonomy.

Run locally with:
    streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.db import get_connection
from src.taxonomy_manager import TaxonomyManager

st.set_page_config(page_title="JPAIS-IJC Legal Taxonomy Console", layout="wide")
st.title("JPAIS-IJC Legal Taxonomy — Human Governance Console")
st.caption("Local-first (127.0.0.1) | Indonesian Judicial College | Zero external APIs")

db_path = BASE_DIR / "database" / "taxonomy.sqlite"
if not db_path.exists():
    st.error("Database not initialised. Run `python scripts/initialise_taxonomy.py` first.")
else:
    conn = get_connection(db_path)
    mgr = TaxonomyManager(conn)
    concepts = mgr.list_concepts()
    st.metric("Total Concepts", len(concepts))
    st.dataframe([
        {
            "Concept ID": c.concept_id,
            "Scheme": c.scheme_id,
            "Preferred Label (ID)": c.preferred_label,
            "English Label": c.english_label,
            "Status": c.status,
            "Review Status": c.review_status,
            "Synthetic": c.is_synthetic,
        }
        for c in concepts
    ])
