"""
JPAIS-IJC 07-Sovereign Legal Memory — Local Research Dashboard (Streamlit).
Run locally on workstation: streamlit run dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.memory_manager import MemoryManager
from src.memory_validator import MemoryValidator
from src.retrieval_orchestrator import RetrievalOrchestrator


def run_dashboard_query(query: str, top_k: int = 5) -> dict:
    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    mgr = MemoryManager(db_path)
    try:
        orch = RetrievalOrchestrator(mgr)
        return orch.retrieve(query, top_k=top_k)
    finally:
        mgr.close()


def get_dashboard_health() -> dict:
    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    mgr = MemoryManager(db_path)
    try:
        return MemoryValidator(mgr).validate_all()
    finally:
        mgr.close()


def main() -> None:
    import streamlit as st

    st.set_page_config(page_title="JPAIS-IJC Sovereign Legal Memory", layout="wide")
    st.title("JPAIS-IJC Sovereign Legal Memory Research Console")
    st.caption("Local-First | Source-Grounded | Human-Governed | Synthetic Demo Mode")

    query = st.text_input("Masukkan kueri hukum (ID / EN):", "wanprestasi kontrak pengadaan 2018")
    top_k = st.slider("Jumlah hasil (Top-K)", min_value=3, max_value=15, value=5)

    if st.button("Jalankan Retrieval"):
        res = run_dashboard_query(query, top_k=top_k)
        st.subheader(f"Retrieval ID: {res['retrieval_id']} ({res['latency_ms']} ms)")
        st.json(res["interpretation"])
        st.subheader("Supporting Passages & Provenance")
        st.table(res["supporting_passages"])
        st.subheader("Graph Traversal Paths")
        st.json(res["retrieval_paths"])
        st.subheader("Citation Validation")
        st.json(res["answer_record"]["citation_validation"])

    with st.sidebar:
        st.header("Memory Integrity")
        if st.button("Validate Integrity"):
            st.json(get_dashboard_health())


if __name__ == "__main__":
    main()
