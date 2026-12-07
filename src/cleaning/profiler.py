"""Problem list: what is wrong with a file before anything is changed."""

import pandas as pd

from .missing import is_blank
from .pipeline import DEFAULT_CONFIG, PARSERS


def find_problems(df: pd.DataFrame, config: dict | None = None) -> pd.DataFrame:
    cfg = {**DEFAULT_CONFIG, **(config or {})}
    rows = []

    duplicates = int(df.duplicated(subset=cfg["duplicate_subset"]).sum())
    if duplicates:
        rows.append(("(whole row)", "Duplicate rows", duplicates, ""))

    for col in df.columns:
        blank = df[col].map(is_blank)
        if blank.any():
            rows.append((col, "Blank values", int(blank.sum()), ""))
        for key, parser, _, _, _, problem in PARSERS:
            if col in cfg[key]:
                _, bad = parser(df[col])
                if bad.any():
                    examples = ", ".join(str(v) for v in df[col][bad].unique()[:3])
                    rows.append((col, problem.capitalize(), int(bad.sum()), examples))

    return pd.DataFrame(rows, columns=["Column", "Problem", "Rows", "Examples"])
