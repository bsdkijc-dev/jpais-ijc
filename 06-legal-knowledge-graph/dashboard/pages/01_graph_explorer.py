"""Graph Explorer page."""

import streamlit as st
from src.graph_manager import create_graph_backend

st.title("Graph Explorer")
backend = create_graph_backend("sqlite", "database/sqlite/jpais_graph.db")
nodes = backend.get_all_nodes()
node_types = sorted({n.node_type for n in nodes})
selected_type = st.selectbox("Filter by Node Type", ["ALL"] + node_types)

filtered = [n for n in nodes if selected_type == "ALL" or n.node_type == selected_type]
st.write(f"Showing {len(filtered)} nodes")
st.json([{"node_id": n.node_id, "node_type": n.node_type, "classification": n.data_classification.value, "properties": n.properties} for n in filtered[:50]])
backend.close()
