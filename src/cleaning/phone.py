"""Standardise messy phone numbers to a single digits-only format."""

import re

import pandas as pd

from .missing import is_blank

# 10-digit local numbers, optionally with a leading country code (1-3 digits).
VALID_LENGTHS = (10, 11, 12, 13)


def _clean_one(value):
    if pd.isna(value):
        return None, False
    digits = re.sub(r"\D", "", str(value))

    if not digits:
        text = str(value).strip()
        return (text or None), False

    # Drop the domestic trunk prefix: 09876543210 -> 9876543210.
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]

    if len(digits) in VALID_LENGTHS:
        if len(digits) == 10:
            formatted = f"+91-{digits}"
        else:
            country_len = len(digits) - 10
            formatted = f"+{digits[:country_len]}-{digits[country_len:]}"
        return formatted, True

    return str(value).strip(), False


def standardize_phones(series: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Return (standardized_series, could_not_fix_mask)."""
    cleaned = series.map(_clean_one)
    values = cleaned.map(lambda pair: pair[0])
    ok_mask = cleaned.map(lambda pair: pair[1])
    return values, ~ok_mask & ~series.map(is_blank)
