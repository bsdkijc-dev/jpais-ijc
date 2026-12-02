"""Optional local Streamlit dashboard for JPAIS-IJC 08 AI Evaluation."""

from __future__ import annotations

import streamlit as st

from dashboard.data_access import (
    fetch_domain_scorecard,
    fetch_governance_summary,
    fetch_overview_metrics,
    fetch_public_safe_datasets,
)

st.set_page_config(page_title="JPAIS-IJC 08 AI Evaluation", layout="wide")
st.title("JPAIS-IJC 08 — AI Evaluation, Reliability & Safety")
st.caption("Decision-support evidence only. Human review and approval are mandatory.")

overview = fetch_overview_metrics()
tab_a, tab_b, tab_c, tab_d, tab_e = st.tabs([
    "A. Evaluation Overview",
    "B. Component Scorecards",
    "C. Error Analysis",
    "D. Benchmark Comparison",
    "E. Governance",
])

with tab_a:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Benchmarks", overview["benchmarks_count"])
    c2.metric("Datasets", overview["datasets_count"])
    c3.metric("Evaluation Runs", overview["runs_count"])
    c4.metric("Outstanding Human Reviews", overview["outstanding_human_reviews"])
    if overview["latest_run"]:
        st.json(overview["latest_run"])

with tab_b:
    latest = overview.get("latest_run")
    if latest:
        st.json(fetch_domain_scorecard(latest["evaluation_run_id"]))
    else:
        st.info("No evaluation runs recorded yet.")

with tab_c:
    st.info("Error breakdown is persisted in `evaluation_errors` and `reports/errors/15_error_analysis_report.md`.")

with tab_d:
    st.info("Run-to-run regression comparisons are stored in `test_executions` and `reports/benchmark/16_regression_evaluation_report.md`.")

with tab_e:
    st.subheader("Public-Release Approved Datasets")
    st.json(fetch_public_safe_datasets(public_only=True))
    st.subheader("Human Approvals & Reproducibility")
    st.json(fetch_governance_summary())
