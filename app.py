"""Streamlit upload page: drop a messy Excel/CSV file, get a cleaned file back.

Run with: streamlit run app.py
"""

import io
import json
import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from cleaning import clean_dataframe  # noqa: E402
from cleaning.files import load_table, write_workbook  # noqa: E402

st.set_page_config(page_title="Data Cleaning Toolkit", page_icon="\U0001F9F9")
st.title("Data Cleaning & Excel Automation Toolkit")
st.caption(
    "Upload a messy sales/stock/customer file. Your original file is never "
    "changed — rows the tool can't fix are flagged in a separate sheet instead "
    "of being deleted."
)

with st.sidebar:
    st.header("Column rules")
    st.caption("Match these to your file's column names before cleaning.")
    default_settings_path = "settings.json"
    if os.path.exists(default_settings_path):
        with open(default_settings_path, "r", encoding="utf-8") as f:
            default_settings = json.load(f)
    else:
        default_settings = {}

    settings_text = st.text_area(
        "settings.json contents",
        value=json.dumps(default_settings, indent=2),
        height=320,
    )

uploaded = st.file_uploader("Upload a .csv or .xlsx file", type=["csv", "xlsx", "xls"])

if uploaded is not None:
    try:
        config = json.loads(settings_text)
    except json.JSONDecodeError as exc:
        st.error(f"settings.json is not valid JSON: {exc}")
        st.stop()

    df = load_table(uploaded, uploaded.name)

    st.subheader("Preview of uploaded file")
    st.dataframe(df.head(10))

    if st.button("Clean this file", type="primary"):
        clean_df, flagged_df, report_df = clean_dataframe(df, config)

        st.subheader("Cleaning report")
        st.dataframe(report_df, hide_index=True)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Clean rows", len(clean_df))
        with col2:
            st.metric("Flagged rows", len(flagged_df))

        st.subheader("Clean data (preview)")
        st.dataframe(clean_df.head(20))

        if len(flagged_df) > 0:
            st.subheader("Flagged rows (need a human look)")
            st.dataframe(flagged_df)

        buffer = io.BytesIO()
        write_workbook(buffer, clean_df, flagged_df, report_df)
        buffer.seek(0)

        base_name = os.path.splitext(uploaded.name)[0]
        st.download_button(
            "Download cleaned Excel file",
            data=buffer,
            file_name=f"{base_name}_clean.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
else:
    st.info("Waiting for a file. Try `data/sample_messy_sales.csv` to see it in action.")
