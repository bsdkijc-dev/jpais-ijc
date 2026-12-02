"""Evaluation and Bias Monitoring dashboard page."""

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

from src.bias_monitor import BiasMonitor
from src.database import ClassificationDatabase


def render() -> None:
    if st is None:
        return
    st.header("Coverage, Bias & Disagreement Monitoring")
    db = ClassificationDatabase(ROOT / "database" / "classification.sqlite")
    diag = BiasMonitor(db).generate_diagnostics()
    st.json(diag)


if __name__ == "__main__":
    render()
