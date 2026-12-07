"""Missing-value handling.

Required columns with a blank cell make the whole row "unfixable" (flagged,
never silently dropped). Optional columns just get a filled placeholder and
a count of how many cells were filled.
"""

import pandas as pd


def is_blank(value) -> bool:
    if pd.isna(value):
        return True
    return str(value).strip() == ""


def fill_optional_missing(series: pd.Series, fill_value="Unknown") -> tuple[pd.Series, int]:
    blank_mask = series.map(is_blank)
    filled = series.where(~blank_mask, fill_value)
    return filled, int(blank_mask.sum())


def flag_required_missing(df: pd.DataFrame, required_columns: list[str]) -> pd.Series:
    """Return a boolean mask: True where any required column is blank."""
    if not required_columns:
        return pd.Series(False, index=df.index)
    mask = pd.Series(False, index=df.index)
    for col in required_columns:
        if col in df.columns:
            mask = mask | df[col].map(is_blank)
    return mask
