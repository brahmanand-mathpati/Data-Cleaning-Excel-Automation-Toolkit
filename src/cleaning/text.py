"""Text normalisation: trimming, case, and email lowercasing."""

import pandas as pd


def normalize_text_case(series: pd.Series, mode: str = "title") -> pd.Series:
    """Trim whitespace and apply a consistent case (title/lower/upper)."""
    cleaned = series.map(lambda v: str(v).strip() if pd.notna(v) else v)
    cleaned = cleaned.map(lambda v: " ".join(str(v).split()) if pd.notna(v) else v)

    if mode == "title":
        return cleaned.map(lambda v: v.title() if pd.notna(v) else v)
    if mode == "lower":
        return cleaned.map(lambda v: v.lower() if pd.notna(v) else v)
    if mode == "upper":
        return cleaned.map(lambda v: v.upper() if pd.notna(v) else v)
    return cleaned
