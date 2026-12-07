import os
import sys
import time

import openpyxl
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cleaning.currency import standardize_currency
from cleaning.dates import standardize_dates
from cleaning.files import load_table, write_workbook
from cleaning.duplicates import drop_exact_duplicates
from cleaning.missing import flag_required_missing, fill_optional_missing
from cleaning.phone import standardize_phones
from cleaning.pipeline import CleanResult, clean_dataframe
from cleaning.profiler import find_problems
from cleaning.profiles import PROFILE_NAMES, detect_profile, load_config, missing_columns, profile_path
from cleaning.text import normalize_text_case


# ---------- dates ----------

def test_standardize_dates_handles_mixed_formats():
    series = pd.Series(["2024-01-05", "01/05/2024", "05-01-2024", "January 5, 2024"])
    result, bad_mask = standardize_dates(series)
    assert bad_mask.sum() == 0
    assert result.iloc[0] == "2024-01-05"


def test_standardize_dates_flags_unparseable():
    series = pd.Series(["not a date", ""])
    result, bad_mask = standardize_dates(series)
    assert bad_mask.tolist() == [True, False]  # blanks are a missing-value matter


# ---------- phone ----------

def test_standardize_phones_formats_ten_digits():
    series = pd.Series(["9876543210", "(987) 654-3210", "987-654-3210"])
    result, bad_mask = standardize_phones(series)
    assert bad_mask.sum() == 0
    assert all(v == "+91-9876543210" for v in result)


def test_standardize_phones_flags_garbage():
    series = pd.Series(["12345", "N/A"])
    _, bad_mask = standardize_phones(series)
    assert bad_mask.sum() == 2


# ---------- currency ----------

def test_standardize_currency_strips_symbols():
    series = pd.Series(["$1,234.50", "USD 99.00", "(50.00)"])
    result, bad_mask = standardize_currency(series)
    assert bad_mask.sum() == 0
    assert result.iloc[0] == 1234.50
    assert result.iloc[2] == -50.00


def test_standardize_currency_flags_bad_values():
    series = pd.Series(["N/A", "12.34.56"])
    _, bad_mask = standardize_currency(series)
    assert bad_mask.sum() == 2


# ---------- text ----------

def test_normalize_text_case_title():
    series = pd.Series(["  priya   sharma ", "VIKRAM singh"])
    result = normalize_text_case(series, mode="title")
    assert result.iloc[0] == "Priya Sharma"
    assert result.iloc[1] == "Vikram Singh"


# ---------- duplicates ----------

def test_drop_exact_duplicates_removes_copies():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    deduped, removed = drop_exact_duplicates(df)
    assert removed == 1
    assert len(deduped) == 2


# ---------- missing values ----------

def test_fill_optional_missing_counts_blanks():
    series = pd.Series(["Mumbai", "", None, "Pune"])
    filled, count = fill_optional_missing(series, fill_value="Unknown")
    assert count == 2
    assert filled.iloc[1] == "Unknown"
    assert filled.iloc[2] == "Unknown"


def test_flag_required_missing_detects_blank_required_field():
    df = pd.DataFrame({"order_id": ["A1", ""], "customer_name": ["Amit", "Priya"]})
    mask = flag_required_missing(df, ["order_id", "customer_name"])
    assert mask.tolist() == [False, True]


# ---------- end-to-end pipeline ----------

@pytest.fixture
def sample_messy_df():
    return pd.DataFrame(
        {
            "order_id": ["ORD1001", "ORD1001", "ORD1002", ""],
            "customer_name": ["amit sharma", "amit sharma", "PRIYA VERMA", "Rohan Singh"],
            "phone": ["9876543210", "9876543210", "N/A", "987-654-3211"],
            "order_date": ["2024-01-05", "2024-01-05", "01/06/2024", "unknown"],
            "unit_price": ["$199.00", "$199.00", "299.00", "USD 99.00"],
            "total": ["$199.00", "$199.00", "299.00", "USD 99.00"],
            "city": ["mumbai", "mumbai", None, "pune"],
            "product": ["laptop stand", "laptop stand", "USB CABLE", "keyboard"],
        }
    )


def test_pipeline_removes_duplicates(sample_messy_df):
    clean_df, flagged_df, report_df, _ = clean_dataframe(sample_messy_df)
    total_rows = len(clean_df) + len(flagged_df)
    assert total_rows == 3  # one exact duplicate removed out of 4 input rows


def test_pipeline_flags_unfixable_rows_instead_of_dropping(sample_messy_df):
    clean_df, flagged_df, report_df, _ = clean_dataframe(sample_messy_df)
    # Row with phone "N/A" and row with blank order_id / date "unknown" should be flagged.
    assert len(flagged_df) >= 2
    assert len(clean_df) >= 1


def test_pipeline_report_has_expected_metrics(sample_messy_df):
    report_df = clean_dataframe(sample_messy_df).report
    metrics = report_df["Metric"].tolist()
    assert "Exact duplicates removed" in metrics
    assert "Clean rows delivered" in metrics


def test_pipeline_never_mutates_original_dataframe(sample_messy_df):
    original = sample_messy_df.copy(deep=True)
    clean_dataframe(sample_messy_df)
    pd.testing.assert_frame_equal(sample_messy_df, original)


# ---------- regressions ----------

def test_rupee_prefix_is_not_read_as_decimal_point():
    result, bad_mask = standardize_currency(pd.Series(["Rs. 500", "\u20b91,200", "12abc"]))
    assert result.iloc[:2].tolist() == [500.0, 1200.0]
    assert bad_mask.tolist() == [False, False, True]


def test_relative_date_words_are_flagged_not_guessed():
    _, bad_mask = standardize_dates(pd.Series(["today", "now"]))
    assert bad_mask.all()


def test_trunk_zero_is_dropped_from_phone():
    result, _ = standardize_phones(pd.Series(["09876543210"]))
    assert result.iloc[0] == "+91-9876543210"


def test_blank_optional_phone_does_not_flag_row():
    df = pd.DataFrame({"order_id": ["A1"], "customer_name": ["Amit"], "phone": [""],
                       "order_date": ["2024-01-05"], "total": ["10"]})
    clean_df, flagged_df, _, _ = clean_dataframe(df)
    assert (len(clean_df), len(flagged_df)) == (1, 0)


def test_report_counts_only_changed_values():
    df = pd.DataFrame({"order_date": ["2024-01-05", "01/06/2024", ""]})
    report_df = clean_dataframe(df, {"required_columns": []}).report
    report = dict(zip(report_df["Metric"], report_df["Value"]))
    assert report["Dates fixed (order_date)"] == 1


def test_files_keep_text_and_never_create_formulas(tmp_path):
    source = tmp_path / "in.csv"
    source.write_text("phone,note\n9876543210,=1+1\n,N/A\n", encoding="utf-8")
    df = load_table(source, source.name)
    assert df["phone"].tolist() == ["9876543210", ""]
    assert df["note"].iloc[1] == "N/A"
    out = tmp_path / "out.xlsx"
    write_workbook(out, CleanResult(df, df, df, df))
    assert openpyxl.load_workbook(out)["Clean"]["B2"].data_type == "s"


# ---------- change log, file types, problem list ----------

ROOT = os.path.join(os.path.dirname(__file__), "..")
SAMPLES = {"sales": "sample_messy_sales.csv", "stock": "sample_messy_stock.csv",
           "customers": "sample_messy_customers.csv"}


def load_sample(name):
    path = os.path.join(ROOT, "data", SAMPLES[name])
    return load_table(path, path)


def test_changes_say_where_what_and_why(sample_messy_df):
    result = clean_dataframe(sample_messy_df)
    log = result.changes
    duplicate = log[log["Column"] == "(whole row)"].iloc[0]
    assert (duplicate["Row"], duplicate["Reason"]) == (3, "Duplicate of row 2")
    date = log[log["Column"] == "order_date"].iloc[0]
    assert (date["Row"], date["Before"], date["After"]) == (4, "01/06/2024", "2024-01-06")


def test_flagged_rows_name_their_row_and_problem(sample_messy_df):
    flagged = clean_dataframe(sample_messy_df).flagged
    assert flagged["source_row"].tolist() == [4, 5]
    assert flagged["problem"].iloc[0] == "phone: not a valid phone number"
    assert "order_id: required value is blank" in flagged["problem"].iloc[1]


@pytest.mark.parametrize("name", PROFILE_NAMES)
def test_each_file_type_is_detected_and_fully_covered(name):
    df = load_sample(name)
    assert detect_profile(df.columns) == name
    assert missing_columns(df.columns, load_config(profile_path(name))) == []


# ---------- acceptance criteria from the project brief ----------

@pytest.mark.parametrize("name", PROFILE_NAMES)
def test_no_rows_lost_and_all_duplicates_removed(name):
    df = load_sample(name)
    result = clean_dataframe(df, load_config(profile_path(name)))
    assert len(result.clean) + len(result.flagged) == len(df.drop_duplicates())
    removed = result.changes["Column"] == "(whole row)"
    assert removed.sum() == int(df.duplicated().sum()) > 0


@pytest.mark.parametrize("name", PROFILE_NAMES)
def test_every_clean_date_is_iso(name):
    config = load_config(profile_path(name))
    clean = clean_dataframe(load_sample(name), config).clean
    for col in config["date_columns"]:
        assert clean[col].dropna().str.fullmatch(r"\d{4}-\d{2}-\d{2}").all()


def test_ten_thousand_rows_in_under_thirty_seconds(tmp_path):
    base = load_sample("sales")
    big = pd.concat([base] * 53, ignore_index=True)
    big["order_id"] = big.index.astype(str)
    start = time.perf_counter()
    write_workbook(tmp_path / "big.xlsx", clean_dataframe(big))
    assert time.perf_counter() - start < 30


def test_problem_list_reports_without_changing_data(sample_messy_df):
    original = sample_messy_df.copy(deep=True)
    problems = find_problems(sample_messy_df)
    assert problems.loc[problems["Problem"] == "Duplicate rows", "Rows"].item() == 1
    assert "N/A" in problems.loc[problems["Column"] == "phone", "Examples"].iloc[-1]
    pd.testing.assert_frame_equal(sample_messy_df, original)
