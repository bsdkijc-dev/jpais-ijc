"""Quality & Provenance Monitor page."""

import streamlit as st
from src.graph_manager import create_graph_backend
from src.graph_validator import validate_graph
from src.provenance_manager import audit_provenance

st.title("Quality & Provenance Monitor")
backend = create_graph_backend("sqlite", "database/sqlite/jpais_graph.db")
st.subheader("Provenance Audit")
st.json(audit_provenance(backend))
st.subheader("Validation Findings")
st.json(validate_graph(backend)["findings"])
backend.close()
