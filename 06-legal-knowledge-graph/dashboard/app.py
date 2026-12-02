"""Local Streamlit Dashboard for JPAIS-IJC Legal Knowledge Graph."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from src.graph_analytics import compute_graph_analytics
from src.graph_manager import create_graph_backend
from src.graph_validator import validate_graph

st.set_page_config(page_title="JPAIS-IJC Legal Knowledge Graph", layout="wide")
st.title("JPAIS-IJC Sovereign Legal Knowledge Graph")
st.caption("Local-first, source-grounded, human-governed legal knowledge infrastructure.")

backend = create_graph_backend("sqlite", "database/sqlite/jpais_graph.db")
val = validate_graph(backend)
analytics = compute_graph_analytics(backend)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Nodes", val["total_nodes"])
col2.metric("Total Relationships", val["total_relationships"])
col3.metric("Quality Score", f"{val['quality_score']}/100")
col4.metric("Release Gate", val["release_gate"])

st.subheader("Node Distribution")
st.bar_chart(analytics["node_counts_by_type"])

st.subheader("Relationship Distribution")
st.bar_chart(analytics["relationship_counts_by_type"])
backend.close()
