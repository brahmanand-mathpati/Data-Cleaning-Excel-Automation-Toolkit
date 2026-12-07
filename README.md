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
├── settings.json                 # which column means what (edit, don't hard-code)
├── scripts/generate_sample_data.py  # builds the synthetic demo file
├── data/sample_messy_sales.csv   # synthetic messy sample (no real customer data)
├── src/cleaning/                 # the cleaning rules themselves
│   ├── dates.py
│   ├── phone.py
│   ├── currency.py
│   ├── text.py
│   ├── missing.py
│   ├── duplicates.py
│   ├── report.py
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

The command-line version writes `cleaned_output/<name>_clean.xlsx` with three
sheets: **Clean**, **Flagged**, and **Report** (counts of what was fixed,
removed, or flagged).

## Adapting it to a new file layout

Column names differ between clients. Instead of changing code, edit
`settings.json`:

```json
{
  "date_columns": ["order_date"],
  "phone_columns": ["phone"],
  "currency_columns": ["unit_price", "total"],
  "number_columns": ["quantity"],
  "title_case_columns": ["customer_name", "city", "product"],
  "lower_case_columns": ["email"],
  "required_columns": ["order_id", "customer_name", "order_date", "total"],
  "optional_fill_columns": ["city"],
  "duplicate_subset": null
}
```

`duplicate_subset: null` compares every column when checking for duplicates;
set it to a list of column names (e.g. `["order_id"]`) to only match on those.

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
- Handles up to 3 file types per the starter-gig scope; add more by widening
  `settings.json` with another rule set.
- Client/production data should never be committed to this repo or used in
  a public portfolio — use a public dataset (e.g. Kaggle retail data) and
  mask any PII shown publicly, as the project brief requires.
