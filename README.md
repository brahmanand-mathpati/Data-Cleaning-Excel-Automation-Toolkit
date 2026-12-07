# Data Cleaning & Excel Automation Toolkit

Turns a messy sales/stock/customer Excel or CSV export into a clean file in
seconds, instead of someone doing it by hand every week.

Built for a small trading/retail business whose staff copy-paste-fix files
full of duplicates, mixed date formats, broken phone numbers, currency
symbols, and blank cells before they can trust their own reports.

## What it fixes

| Problem | Rule |
|---|---|
| Duplicate rows | Exact duplicates removed, first copy kept |
| Mixed date formats | Standardised to `YYYY-MM-DD` |
| Messy phone numbers | Standardised to `+<country>-<10 digits>` |
| Currency symbols (`$`, `USD`, commas, parentheses) | Parsed to plain numbers |
| Inconsistent text case | Names/cities/products → Title Case, emails → lowercase |
| Missing values | Optional fields filled with a placeholder; rows missing a **required** field are flagged, never silently dropped |

Rows the tool cannot safely fix are moved to a separate **Flagged** sheet
instead of being deleted or guessed at. The original input file is never
modified.

**Ambiguous dates:** `03/04/2024` is read as month/day (March 4) and
`03-04-2024` as day-month (3 April). Confirm this with the client and reorder
`KNOWN_FORMATS` in `src/cleaning/dates.py` if their files differ. Phone numbers
without a country code are assumed to be Indian (`+91`).

## Screenshots

| Upload | Results | Rows to check |
|---|---|---|
| ![Upload](docs/screenshots/1-home.png) | ![Results](docs/screenshots/2-results.png) | ![Rows to check](docs/screenshots/3-rows-to-check.png) |

A cleaned example is in [docs/sample_output.xlsx](docs/sample_output.xlsx) and
the client sign-off template is in [docs/rules-sheet.md](docs/rules-sheet.md).

## Project layout

```
.
├── app.py                        # Streamlit upload page
├── ui.py                         # page styles and layout sections
├── .streamlit/config.toml        # theme and local-only server settings
├── clean_cli.py                  # one-click command-line version
├── profiles/                     # column rules for sales, stock, customers
├── scripts/generate_sample_data.py  # builds the synthetic demo file
├── data/                         # synthetic messy samples (no real customer data)
├── src/cleaning/                 # the cleaning rules themselves
│   ├── dates.py
│   ├── phone.py
│   ├── currency.py
│   ├── text.py
│   ├── missing.py
│   ├── duplicates.py
│   ├── report.py
│   ├── profiles.py               # file types and detection
│   ├── profiler.py               # problem list before cleaning
│   ├── files.py                  # load input, write the result workbook
│   └── pipeline.py               # wires every rule together
└── tests/test_cleaning.py        # pytest suite
```

## Quick start

On Windows, double-click `start_app.bat`. The first run installs everything.

Or by hand:

```powershell
pip install -r requirements.txt

# Command-line, one click
python clean_cli.py data/sample_messy_sales.csv

# Or the upload page
streamlit run app.py
```

Both versions give an Excel file with four sheets:

| Sheet | Contents |
|---|---|
| Clean | Rows that passed every rule |
| Flagged | Rows for a person to check, with the source row number and the problem |
| Report | Counts of what was fixed, removed and flagged |
| Changes | Every edit: row, column, before, after and why |

To see what is wrong with a file before changing anything:

```powershell
python clean_cli.py data/sample_messy_stock.csv --problems-only
```

## File types

| Type | Expected columns |
|---|---|
| sales | order_id, customer_name, phone, email, order_date, product, quantity, unit_price, total, city |
| stock | sku, product, category, quantity, unit_cost, last_restocked, supplier |
| customers | customer_id, customer_name, phone, email, city, signup_date |

The type is detected from the column names, or chosen with `--type`. If a
client's headers differ, edit the matching file in `profiles/` (or the rules
panel on the page). `duplicate_subset: null` compares every column; set it to a
list such as `["order_id"]` to match on those only.

## Running the tests

```powershell
pip install -r requirements.txt
pytest tests/ -v
```

The tests cover each cleaning rule individually plus the full pipeline
end-to-end (duplicates removed, bad rows flagged not dropped, original
DataFrame never mutated).

## Regenerating the sample data

The sample file is synthetic — no real client data — built to match the
kinds of mess described in the project brief (duplicates, mixed date
formats, broken phones, currency symbols, blanks):

```powershell
python scripts/generate_sample_data.py
```

## Notes on scope

- Runs entirely locally: files never leave the machine, no cloud services,
  no logins required.
- Designed for Windows + Python 3.12, using `pandas` + `openpyxl`.
- Handles 3 file types, the limit of the starter scope.
- Client/production data should never be committed to this repo or used in
  a public portfolio — use a public dataset (e.g. Kaggle retail data) and
  mask any PII shown publicly, as the project brief requires.
