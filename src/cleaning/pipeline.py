"""Glue code: run every cleaning rule over a DataFrame and produce
(clean_df, flagged_df, report_df).

Which column plays which role is driven by a `config` dict instead of being
hard-coded, so a new file layout only needs a new config, not new code
(see risks section of the project brief: "New file layout appears").
"""

from collections import OrderedDict

import pandas as pd

from .currency import standardize_currency
from .dates import standardize_dates
from .duplicates import drop_exact_duplicates
from .missing import fill_optional_missing, flag_required_missing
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


# (config key, parser, report label, label for failures)
PARSERS = [
    ("date_columns", standardize_dates, "Dates", "unparseable"),
    ("phone_columns", standardize_phones, "Phones", "unfixable"),
    ("currency_columns", standardize_currency, "Currency", "unparseable"),
    ("number_columns", standardize_currency, "Numbers", "unparseable"),
]


def _count_changed(before: pd.Series, after: pd.Series, bad_mask: pd.Series) -> int:
    changed = before.astype(str).str.strip() != after.astype(str)
    return int((changed & ~bad_mask & after.notna()).sum())


def clean_dataframe(df: pd.DataFrame, config: dict | None = None):
    cfg = {**DEFAULT_CONFIG, **(config or {})}
    stats = OrderedDict()
    working = df.copy()
    stats["Rows received"] = len(working)

    # 1. Exact duplicates go first so every later count reflects unique rows.
    working, removed = drop_exact_duplicates(working, subset=cfg["duplicate_subset"])
    stats["Exact duplicates removed"] = removed

    unfixable_mask = pd.Series(False, index=working.index)

    # 2-4. Dates, phones, amounts. "Fixed" counts only cells whose value changed.
    for key, parser, label, failure in PARSERS:
        for col in cfg[key]:
            if col in working.columns:
                before = working[col]
                after, bad_mask = parser(before)
                working[col] = after
                # Numbers turning from text into numbers is not a visible fix.
                if parser is standardize_currency:
                    plain = pd.to_numeric(before, errors="coerce")
                    already_ok = plain.notna() & (plain == pd.to_numeric(after, errors="coerce"))
                    changed = int((~already_ok & ~bad_mask & after.notna()).sum())
                else:
                    changed = _count_changed(before, after, bad_mask)
                stats[f"{label} fixed ({col})"] = changed
                stats[f"{label} {failure} ({col})"] = int(bad_mask.sum())
                unfixable_mask = unfixable_mask | bad_mask

    # 5. Text case normalisation (not a fixability concern, just tidy-up).
    for col in cfg["title_case_columns"]:
        if col in working.columns:
            working[col] = normalize_text_case(working[col], mode="title")
    for col in cfg["lower_case_columns"]:
        if col in working.columns:
            working[col] = normalize_text_case(working[col], mode="lower")

    # 6. Missing values: optional columns get filled, required ones get flagged.
    total_filled = 0
    for col in cfg["optional_fill_columns"]:
        if col in working.columns:
            working[col], filled = fill_optional_missing(working[col])
            total_filled += filled
    stats["Missing values filled (optional columns)"] = total_filled

    required_missing_mask = flag_required_missing(working, cfg["required_columns"])
    stats["Rows flagged: required field missing"] = int(required_missing_mask.sum())

    flagged_mask = unfixable_mask | required_missing_mask
    flagged_df = working[flagged_mask].copy()
    clean_df = working[~flagged_mask].copy()

    stats["Rows flagged (unfixable, moved to review sheet)"] = int(flagged_mask.sum())
    stats["Clean rows delivered"] = len(clean_df)

    return clean_df, flagged_df, build_report(stats)
