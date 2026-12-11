"""Optional local Streamlit Metadata Quality Dashboard for JPAIS-IJC.

All statistics derive directly from the SQLite database.
Synthetic demonstration data is clearly labelled.
Personal information is omitted from display.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="JPAIS-IJC Metadata Quality Dashboard", layout="wide")
st.title("JPAIS-IJC Judgment Metadata Quality Dashboard")
st.caption("Local-first registry monitor | Governance alignment: PENDING_GOVERNANCE_APPROVAL")

db_path = st.sidebar.text_input("SQLite Registry Path", value="jpais_metadata.db")
if not Path(db_path).exists():
    st.warning(f"Database file not found at `{db_path}`. Initialize the registry or run an import/extraction first.")
    st.stop()

conn = sqlite3.connect(db_path)
df = pd.read_sql_query(
    """
    SELECT metadata_id, court_name_normalised, case_type_normalised, judgment_date,
           case_number_normalised, field_completeness, human_review_status,
           data_classification, publication_eligibility
    FROM judgment_metadata
    """,
    conn,
)
dup_count = conn.execute("SELECT COUNT(*) FROM duplicate_candidates").fetchone()[0]
conn.close()

if (df["data_classification"] == "SYNTHETIC_DEMO").any():
    st.info("Notice: This registry contains SYNTHETIC_DEMO records clearly labelled for demonstration/testing.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Metadata Records", len(df))
c2.metric("Pending Human Reviews", int((df["human_review_status"] == "PENDING_HUMAN_REVIEW").sum()))
c3.metric("Verified Records", int(df["human_review_status"].isin(["VERIFIED", "APPROVED_FOR_DOWNSTREAM_USE"]).sum()))
c4.metric("Duplicate Candidates", int(dup_count))

c5, c6, c7, c8 = st.columns(4)
c5.metric("Missing Case Numbers", int(df["case_number_normalised"].isna().sum()))
c6.metric("Missing Judgment Dates", int(df["judgment_date"].isna().sum()))
c7.metric("Unmapped Court Names", int(df["court_name_normalised"].isna().sum()))
c8.metric("Unmapped Case Types", int((df["case_type_normalised"] == "UNMAPPED").sum()))

st.subheader("Records by Court")
st.bar_chart(df["court_name_normalised"].fillna("UNMAPPED").value_counts())

st.subheader("Records by Case Type")
st.bar_chart(df["case_type_normalised"].fillna("UNMAPPED").value_counts())

st.subheader("Records Eligible for Downstream Use")
eligible_df = df[df["human_review_status"] == "APPROVED_FOR_DOWNSTREAM_USE"]
st.metric("Eligible Count", len(eligible_df))
st.dataframe(eligible_df[["metadata_id", "court_name_normalised", "case_type_normalised", "judgment_date", "data_classification"]])
