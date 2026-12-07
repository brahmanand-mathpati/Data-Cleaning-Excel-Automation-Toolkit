"""One-click cleaning script.

Usage:
    python clean_cli.py path/to/messy_file.csv
    python clean_cli.py stock.xlsx --type stock
    python clean_cli.py file.csv --settings my_rules.json
    python clean_cli.py file.csv --problems-only

Writes <name>_clean.xlsx into the output directory, with four sheets:
Clean, Flagged, Report and Changes. The original input file is never modified.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from cleaning import clean_dataframe  # noqa: E402
from cleaning.files import load_table, write_workbook  # noqa: E402
from cleaning.profiler import find_problems  # noqa: E402
from cleaning.profiles import (  # noqa: E402
    PROFILE_NAMES, detect_profile, load_config, missing_columns, profile_path)


def main():
    parser = argparse.ArgumentParser(description="Clean a messy Excel/CSV file.")
    parser.add_argument("input_file", help="Path to the messy .csv or .xlsx file")
    parser.add_argument("--type", choices=PROFILE_NAMES, help="File type (detected if omitted)")
    parser.add_argument("--settings", help="Your own column-rules JSON, instead of --type")
    parser.add_argument("--out-dir", default="cleaned_output", help="Where to write the result")
    parser.add_argument("--problems-only", action="store_true",
                        help="List what is wrong with the file and change nothing")
    args = parser.parse_args()

    df = load_table(args.input_file, args.input_file)
    if args.settings:
        rules_path = args.settings
    else:
        rules_path = profile_path(args.type or detect_profile(df.columns))
    config = load_config(rules_path)
    print(f"Rules: {rules_path}")

    absent = missing_columns(df.columns, config)
    if absent:
        print(f"Warning: not checked, column not in file: {', '.join(absent)}")

    if args.problems_only:
        print(find_problems(df, config).to_string(index=False))
        return

    result = clean_dataframe(df, config)

    os.makedirs(args.out_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(args.input_file))[0]
    out_path = os.path.join(args.out_dir, f"{base_name}_clean.xlsx")
    write_workbook(out_path, result)

    print(f"Done. Wrote: {out_path}")
    print(result.report.to_string(index=False))


if __name__ == "__main__":
    main()
