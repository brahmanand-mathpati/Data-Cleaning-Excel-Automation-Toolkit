"""Exact-duplicate detection and removal."""

import pandas as pd


def drop_exact_duplicates(df: pd.DataFrame, subset: list[str] | None = None) -> tuple[pd.DataFrame, int]:
    """Drop exact duplicate rows, keeping the first occurrence.

    Returns (deduplicated_df, number_of_rows_removed).
    """
    before = len(df)
    deduped = df.drop_duplicates(subset=subset, keep="first").reset_index(drop=True)
    removed = before - len(deduped)
    return deduped, removed
