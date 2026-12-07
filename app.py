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
from cleaning.profiler import find_problems  # noqa: E402
from cleaning.profiles import detect_profile, missing_columns, profile_path  # noqa: E402

AUTO = "Detect automatically"
TYPES = {"Sales": "sales", "Stock": "stock", "Customers": "customers"}


def sample_path(name: str) -> str:
    return os.path.join(ROOT, "data", f"sample_messy_{name}.csv")


def show_results(df, name: str, settings_text: str) -> None:
    try:
        config = json.loads(settings_text)
        result = clean_dataframe(df, config)
    except json.JSONDecodeError as exc:
        st.error(f"The column rules are not valid JSON: {exc}")
        return
    except Exception as exc:  # a client sees a message, not a traceback
        st.error(f"This file could not be cleaned: {exc}")
        return
    clean_df, flagged_df, report_df, changes_df = result

    absent = missing_columns(df.columns, config)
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
    write_workbook(buffer, result)
    st.download_button(
        "Download cleaned Excel file",
        data=buffer.getvalue(),
        file_name=f"{os.path.splitext(name)[0]}_clean.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
    )

    clean_tab, flagged_tab, changes_tab, report_tab, original_tab = st.tabs(
        ["Clean data", f"Rows to check ({len(flagged_df)})", "What changed", "Report", "Original"]
    )
    with clean_tab:
        st.dataframe(clean_df, hide_index=True)
    with flagged_tab:
        if flagged_df.empty:
            st.success("Every row passed the rules.")
        else:
            st.dataframe(flagged_df, hide_index=True)
    with changes_tab:
        st.dataframe(changes_df.astype(str), hide_index=True)
    with report_tab:
        st.dataframe(report_df.astype(str), hide_index=True)
    with original_tab:
        st.markdown("**Problems found in your file**")
        st.dataframe(find_problems(df, config), hide_index=True)
        st.markdown("**Your file as uploaded**")
        st.dataframe(df, hide_index=True)


st.set_page_config(page_title="SheetTidy", page_icon="\u2705", layout="wide")
st.html(ui.CSS)
LOCAL = ui.is_local(st.context.url)
st.html(ui.nav(LOCAL))
if st.session_state.get("file") is None and not st.session_state.get("sample"):
    st.html(ui.HERO)

left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
with left:
    st.html(ui.ILLUSTRATION)
with right:
    if not LOCAL:
        st.warning(ui.DEMO_NOTICE)
    uploaded = st.file_uploader("Upload your file", type=["csv", "xlsx", "xls"],
                                label_visibility="collapsed", key="file")
    use_sample = st.toggle("No file handy? Try the sample data", key="sample")
    choice = st.selectbox("File type", [AUTO, *TYPES], key="type")

    df, name = None, ""
    try:
        if uploaded is not None:
            df, name = load_table(uploaded, uploaded.name), uploaded.name
        elif use_sample:
            path = sample_path(TYPES.get(choice, "sales"))
            df, name = load_table(path, path), os.path.basename(path)
    except Exception as exc:
        st.error(f"This file could not be read: {exc}")

    profile = TYPES.get(choice) or (detect_profile(df.columns) if df is not None else "sales")
    with st.expander(f"Column rules for {profile} files (only if your names differ)"):
        with open(profile_path(profile), "r", encoding="utf-8") as f:
            settings_text = st.text_area("Rules", value=f.read(), height=260,
                                         key=f"rules_{profile}", label_visibility="collapsed")

if df is not None:
    show_results(df, name, settings_text)
else:
    st.html(ui.stats(LOCAL))
    st.html(ui.DETAILS)
