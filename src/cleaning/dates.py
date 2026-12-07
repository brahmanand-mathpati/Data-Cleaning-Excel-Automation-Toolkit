"""Standardise messy date strings to YYYY-MM-DD."""

from datetime import datetime

import pandas as pd

from .missing import is_blank

OUTPUT_FORMAT = "%Y-%m-%d"

# Formats seen in real messy exports, tried in order until one parses cleanly.
KNOWN_FORMATS = [
    "%Y-%m-%d",
    "%Y-%m-%d %H:%M:%S",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%m-%d-%Y",
    "%d.%m.%Y",
    "%B %d, %Y",
    "%b %d, %Y",
    "%d %B %Y",
    "%d %b %Y",
    "%Y/%m/%d",
    "%m/%d/%y",
    "%d/%m/%y",
]


def _parse_one(value):
    if pd.isna(value):
        return None, False
    text = str(value).strip()
    if not text:
        return None, False

    for fmt in KNOWN_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime(OUTPUT_FORMAT), True
        except (ValueError, TypeError):
            continue

    # No guessing: anything else goes to a human.
    return text, False


def standardize_dates(series: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Return (standardized_series, could_not_parse_mask). Blanks are not errors."""
    parsed = series.map(_parse_one)
    values = parsed.map(lambda pair: pair[0])
    ok_mask = parsed.map(lambda pair: pair[1])
    return values, ~ok_mask & ~series.map(is_blank)
