"""One-click cleaning script.

Usage:
    python clean_cli.py path/to/messy_file.csv
    python clean_cli.py path/to/messy_file.xlsx --settings settings.json --out-dir cleaned_output

Writes <name>_clean.xlsx into the output directory, with three sheets:
Clean, Flagged, and Report. The original input file is never modified.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from cleaning import clean_dataframe  # noqa: E402
from cleaning.files import load_table, write_workbook  # noqa: E402


def load_settings(path: str | None) -> dict:
    if not path or not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Clean a messy Excel/CSV file.")
    parser.add_argument("input_file", help="Path to the messy .csv or .xlsx file")
    parser.add_argument("--settings", default="settings.json", help="Path to column-rules JSON")
    parser.add_argument("--out-dir", default="cleaned_output", help="Where to write the result")
    args = parser.parse_args()

    df = load_table(args.input_file, args.input_file)
    config = load_settings(args.settings)
    clean_df, flagged_df, report_df = clean_dataframe(df, config)

    os.makedirs(args.out_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(args.input_file))[0]
    out_path = os.path.join(args.out_dir, f"{base_name}_clean.xlsx")

    write_workbook(out_path, clean_df, flagged_df, report_df)

    print(f"Done. Wrote: {out_path}")
    print(report_df.to_string(index=False))


if __name__ == "__main__":
    main()
