"""Glue code: run every cleaning rule over a DataFrame and record what happened.

Which column plays which role is driven by a `config` dict instead of being
hard-coded, so a new file layout only needs a new config, not new code
(see risks section of the project brief: "New file layout appears").
"""

from collections import OrderedDict
from typing import NamedTuple

import pandas as pd

from .currency import standardize_currency
from .dates import standardize_dates
from .duplicates import drop_exact_duplicates
from .missing import fill_optional_missing, flag_required_missing, is_blank
from .phone import standardize_phones
from .report import build_report
from .text import normalize_text_case

DEFAULT_CONFIG = {
    "date_columns": ["order_date"],
    "phone_columns": ["phone"],
    "currency_columns": ["unit_price", "total"],
    "number_columns": ["quantity"],
    "title_case_columns": ["customer_name", "city", "product"],
    "lower_case_columns": ["email"],
    "required_columns": ["order_id", "customer_name", "order_date", "total"],
    "optional_fill_columns": ["city"],
    "duplicate_subset": None,  # None = compare every column
}

# (config key, parser, report label, failure label, reason for a fix, problem if it fails)
PARSERS = [
    ("date_columns", standardize_dates, "Dates", "unparseable",
     "Date put into YYYY-MM-DD", "not a recognised date"),
    ("phone_columns", standardize_phones, "Phones", "unfixable",
     "Phone put into +country-number format", "not a valid phone number"),
    ("currency_columns", standardize_currency, "Currency", "unparseable",
     "Currency symbol and commas removed", "not a number"),
    ("number_columns", standardize_currency, "Numbers", "unparseable",
     "Written as a plain number", "not a number"),
]

CHANGE_COLUMNS = ["Row", "Column", "Before", "After", "Reason"]


class CleanResult(NamedTuple):
    clean: pd.DataFrame
    flagged: pd.DataFrame
    report: pd.DataFrame
    changes: pd.DataFrame


def _changes(column: str, before: pd.Series, after: pd.Series, mask: pd.Series, reason: str) -> pd.DataFrame:
    # Row numbers match the spreadsheet: row 1 is the header.
    return pd.DataFrame({
        "Row": before.index[mask] + 2,
        "Column": column,
        "Before": before[mask].to_numpy(dtype=object),
        "After": after[mask].to_numpy(dtype=object),
        "Reason": reason,
    }, columns=CHANGE_COLUMNS)


def _text_differs(before: pd.Series, after: pd.Series) -> pd.Series:
    return after.notna() & before.notna() & (before.astype(str) != after.astype(str))


def _duplicate_log(df: pd.DataFrame, subset) -> pd.DataFrame:
    keys = subset or list(df.columns)
    first_row = pd.Series(df.index, index=df.index).groupby(
        [df[k] for k in keys], dropna=False, sort=False).transform("first")
    removed = df.duplicated(subset=subset, keep="first")
    return pd.DataFrame({
        "Row": df.index[removed] + 2,
        "Column": "(whole row)",
        "Before": "",
        "After": "removed",
        "Reason": [f"Duplicate of row {r + 2}" for r in first_row[removed]],
    }, columns=CHANGE_COLUMNS)


def clean_dataframe(df: pd.DataFrame, config: dict | None = None) -> CleanResult:
    cfg = {**DEFAULT_CONFIG, **(config or {})}
    stats = OrderedDict()
    working = df.reset_index(drop=True)
    stats["Rows received"] = len(working)
    logs = []

    # 1. Exact duplicates go first so every later count reflects unique rows.
    logs.append(_duplicate_log(working, cfg["duplicate_subset"]))
    working, removed = drop_exact_duplicates(working, subset=cfg["duplicate_subset"])
    stats["Exact duplicates removed"] = removed

    problems = pd.Series("", index=working.index)

    def add_problem(mask: pd.Series, text: str) -> None:
        problems[mask] = problems[mask] + text + "; "

    # 2-4. Dates, phones, amounts. "Fixed" counts only cells whose value changed.
    for key, parser, label, failure, reason, problem in PARSERS:
        for col in cfg[key]:
            if col not in working.columns:
                continue
            before = working[col]
            after, bad_mask = parser(before)
            working[col] = after
            if parser is standardize_currency:
                # "250" becoming the number 250 is not a visible fix.
                plain = pd.to_numeric(before, errors="coerce")
                same = plain.notna() & (plain == pd.to_numeric(after, errors="coerce"))
                changed = ~same & ~bad_mask & after.notna()
            else:
                changed = _text_differs(before, after) & ~bad_mask
            logs.append(_changes(col, before, after, changed, reason))
            stats[f"{label} fixed ({col})"] = int(changed.sum())
            stats[f"{label} {failure} ({col})"] = int(bad_mask.sum())
            add_problem(bad_mask, f"{col}: {problem}")

    # 5. Text tidy-up.
    for key, mode in (("title_case_columns", "title"), ("lower_case_columns", "lower")):
        for col in cfg[key]:
            if col in working.columns:
                before = working[col]
                working[col] = normalize_text_case(before, mode=mode)
                logs.append(_changes(col, before, working[col], _text_differs(before, working[col]),
                                     "Spacing and capitals tidied"))

    # 6. Missing values: optional columns get filled, required ones get flagged.
    total_filled = 0
    for col in cfg["optional_fill_columns"]:
        if col in working.columns:
            before = working[col]
            blank = before.map(is_blank)
            working[col], filled = fill_optional_missing(before)
            total_filled += filled
            logs.append(_changes(col, before, working[col], blank, "Blank filled in"))
    stats["Missing values filled (optional columns)"] = total_filled

    stats["Rows flagged: required field missing"] = int(
        flag_required_missing(working, cfg["required_columns"]).sum())
    for col in cfg["required_columns"]:
        if col in working.columns:
            add_problem(working[col].map(is_blank), f"{col}: required value is blank")

    flagged_mask = problems != ""
    clean_df = working[~flagged_mask].copy()
    flagged_df = working[flagged_mask].copy()
    flagged_df.insert(0, "problem", problems[flagged_mask].str.rstrip("; "), allow_duplicates=True)
    flagged_df.insert(0, "source_row", flagged_df.index + 2, allow_duplicates=True)

    stats["Rows flagged (unfixable, moved to review sheet)"] = int(flagged_mask.sum())
    stats["Clean rows delivered"] = len(clean_df)

    logs = [log for log in logs if not log.empty]
    changes = (pd.concat(logs).sort_values("Row", kind="stable", ignore_index=True)
               if logs else pd.DataFrame(columns=CHANGE_COLUMNS))
    return CleanResult(clean_df, flagged_df, build_report(stats), changes)
