"""Strip currency symbols/commas and parse amounts to plain floats."""

import re

import pandas as pd

from .missing import is_blank

_CURRENCY_RE = re.compile(r"(?i)rs\.?|inr|usd|eur|gbp|[$\u20ac\u00a3\u20b9,\s]")
_NUMBER_RE = re.compile(r"-?(\d+(\.\d*)?|\.\d+)")


def _clean_one(value):
    if pd.isna(value):
        return None, False
    text = str(value).strip()
    if not text:
        return None, False

    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text_to_parse = text[1:-1]
    else:
        text_to_parse = text
    numeric = _CURRENCY_RE.sub("", text_to_parse)

    # Anything left over that is not a plain number is flagged, not guessed.
    if not _NUMBER_RE.fullmatch(numeric):
        return text, False
    amount = float(numeric)

    if negative:
        amount = -abs(amount)

    return round(amount, 2), True


def standardize_currency(series: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Return (numeric_series, could_not_parse_mask)."""
    cleaned = series.map(_clean_one)
    values = cleaned.map(lambda pair: pair[0])
    ok_mask = cleaned.map(lambda pair: pair[1])
    return values, ~ok_mask & ~series.map(is_blank)
