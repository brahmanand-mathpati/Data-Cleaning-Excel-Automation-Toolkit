"""Exact-duplicate detection and removal."""

import pandas as pd


def drop_exact_duplicates(df: pd.DataFrame, subset: list[str] | None = None) -> tuple[pd.DataFrame, int]:
    """Drop exact duplicate rows, keeping the first occurrence and its index.

    Returns (deduplicated_df, number_of_rows_removed).
    """
    deduped = df.drop_duplicates(subset=subset, keep="first")
    return deduped.copy(), len(df) - len(deduped)
