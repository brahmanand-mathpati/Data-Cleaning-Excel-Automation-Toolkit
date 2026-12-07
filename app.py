"""Streamlit upload page: drop a messy Excel/CSV file, get a cleaned file back.

Run with: streamlit run app.py
"""

import io
import json
import os
import sys

import streamlit as st

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))
import ui  # noqa: E402
from cleaning import clean_dataframe  # noqa: E402
from cleaning.files import load_table, write_workbook  # noqa: E402
from cleaning.pipeline import DEFAULT_CONFIG  # noqa: E402

SAMPLE_PATH = os.path.join(ROOT, "data", "sample_messy_sales.csv")
SETTINGS_PATH = os.path.join(ROOT, "settings.json")


def default_settings() -> str:
    if os.path.exists(SETTINGS_PATH):
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            return f.read()
    return json.dumps(DEFAULT_CONFIG, indent=2)


def missing_columns(df, config: dict) -> list[str]:
    merged = {**DEFAULT_CONFIG, **config}
    wanted = [col for key, cols in merged.items() if key.endswith("_columns") for col in cols]
    return sorted(set(wanted) - set(df.columns))


def show_results(source, name: str, settings_text: str) -> None:
    try:
        config = json.loads(settings_text)
        df = load_table(source, name)
        clean_df, flagged_df, report_df = clean_dataframe(df, config)
    except json.JSONDecodeError as exc:
        st.error(f"The column rules are not valid JSON: {exc}")
        return
    except Exception as exc:  # a client sees a message, not a traceback
        st.error(f"This file could not be cleaned: {exc}")
        return

    absent = missing_columns(df, config)
    if absent:
        st.warning(
            "These columns are in the rules but not in your file, so they were not checked: "
            f"{', '.join(absent)}. Change them under 'Column rules' if your names differ."
        )

    report = dict(zip(report_df["Metric"], report_df["Value"]))
    st.html(ui.result_cards(
        received=report["Rows received"],
        duplicates=report["Exact duplicates removed"],
        fixed=sum(v for k, v in report.items() if " fixed (" in k),
        flagged=len(flagged_df),
        clean=len(clean_df),
    ))

    buffer = io.BytesIO()
    write_workbook(buffer, clean_df, flagged_df, report_df)
    st.download_button(
        "Download cleaned Excel file",
        data=buffer.getvalue(),
        file_name=f"{os.path.splitext(name)[0]}_clean.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
    )

    clean_tab, flagged_tab, report_tab, original_tab = st.tabs(
        ["Clean data", f"Rows to check ({len(flagged_df)})", "Report", "Original"]
    )
    with clean_tab:
        st.dataframe(clean_df, hide_index=True)
    with flagged_tab:
        if flagged_df.empty:
            st.success("Every row passed the rules.")
        else:
            st.dataframe(flagged_df, hide_index=True)
    with report_tab:
        st.dataframe(report_df, hide_index=True)
    with original_tab:
        st.dataframe(df, hide_index=True)


st.set_page_config(page_title="SheetTidy", page_icon="✅", layout="wide")
st.html(ui.CSS)
st.html(ui.NAV)
if st.session_state.get("file") is None and not st.session_state.get("sample"):
    st.html(ui.HERO)

left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
with left:
    st.html(ui.ILLUSTRATION)
with right:
    uploaded = st.file_uploader("Upload your file", type=["csv", "xlsx", "xls"],
                                label_visibility="collapsed", key="file")
    use_sample = st.toggle("No file handy? Try the sample data", key="sample")
    with st.expander("Column rules (only if your column names differ)"):
        settings_text = st.text_area("Rules", value=default_settings(), height=260,
                                     label_visibility="collapsed")

if uploaded is not None:
    show_results(uploaded, uploaded.name, settings_text)
elif use_sample:
    show_results(SAMPLE_PATH, os.path.basename(SAMPLE_PATH), settings_text)
else:
    st.html(ui.STATS)
    st.html(ui.DETAILS)
