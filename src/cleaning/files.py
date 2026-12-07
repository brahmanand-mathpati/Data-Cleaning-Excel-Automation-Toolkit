"""Reading input files and writing the four-sheet result workbook."""

import pandas as pd


def load_table(source, name: str) -> pd.DataFrame:
    """Read every cell as the text the user typed.

    Type guessing would turn phone numbers into floats and "N/A" into blanks.
    """
    reader = pd.read_excel if name.lower().endswith((".xlsx", ".xls")) else pd.read_csv
    return reader(source, dtype=str, keep_default_na=False)


def write_workbook(target, result) -> None:
    sheets = {"Clean": result.clean, "Flagged": result.flagged,
              "Report": result.report, "Changes": result.changes}
    with pd.ExcelWriter(target, engine="openpyxl") as writer:
        for sheet_name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=sheet_name, index=False)
            # Input text starting with "=" must stay text, not run as a formula.
            for row in writer.sheets[sheet_name].iter_rows():
                for cell in row:
                    if cell.data_type == "f":
                        cell.data_type = "s"
