# SheetTidy: Data Cleaning & Excel Automation Toolkit

Turns a messy sales, stock or customer spreadsheet into a clean Excel file in
seconds, with a record of every change.

**Live demo: [sheettidy.streamlit.app](https://sheettidy.streamlit.app/)**

> The demo runs on Streamlit's servers. Try it with the sample data or made-up
> files only. For real customer data, [run it on your own computer](#run-it-on-your-computer).

![SheetTidy home page](docs/screenshots/1-home.png)

## The problem

Staff in small trading and retail businesses fix the same exports by hand every
week: duplicate rows, mixed date formats, broken phone numbers, currency
symbols and blank cells. It is slow, and reports built on that data are hard to
trust.

## What it does

| Problem | Rule |
|---|---|
| Duplicate rows | Exact copies removed, first one kept |
| Mixed date formats | Converted to `YYYY-MM-DD` |
| Messy phone numbers | Converted to `+<country>-<number>` |
| Currency symbols and commas | Removed, leaving a number |
| Inconsistent capitals and spacing | Names and cities in Title Case, emails in lowercase |
| Blank optional values | Filled with `Unknown` |
| Values that cannot be fixed, or blank required values | Row set aside for a person to check |

Nothing is silently dropped or guessed, and the original file is never changed.

The result is one Excel file with four sheets
([see an example](docs/sample_output.xlsx)):

| Sheet | Contents |
|---|---|
| Clean | Rows that passed every rule |
| Flagged | Rows to check, with the source row number and the problem |
| Report | Counts of what was fixed, removed and flagged |
| Changes | Every edit: row, column, before, after and reason |

## Try it

1. Open the [live demo](https://sheettidy.streamlit.app/).
2. Switch on **Try the sample data**, or upload a `.csv` or `.xlsx` file.
3. Review the summary and the tabs, then download the cleaned file.

| Results | Rows to check |
|---|---|
| ![Results](docs/screenshots/2-results.png) | ![Rows to check](docs/screenshots/3-rows-to-check.png) |

## Run it on your computer

Files stay on your machine when you run it this way. You need Python 3.12 or
newer.

On Windows, double-click `start_app.bat`. The first run installs everything.

Or by hand:

```powershell
git clone https://github.com/brahmanand-mathpati/Data-Cleaning-Excel-Automation-Toolkit.git
cd Data-Cleaning-Excel-Automation-Toolkit
pip install -r requirements.txt
streamlit run app.py
```

### Command line

```powershell
# Clean a file; the result goes to cleaned_output/
python clean_cli.py data/sample_messy_sales.csv

# List what is wrong with a file without changing anything
python clean_cli.py data/sample_messy_stock.csv --problems-only
```

## File types

| Type | Expected columns |
|---|---|
| sales | order_id, customer_name, phone, email, order_date, product, quantity, unit_price, total, city |
| stock | sku, product, category, quantity, unit_cost, last_restocked, supplier |
| customers | customer_id, customer_name, phone, email, city, signup_date |

The type is detected from the column names, or chosen on the page or with
`--type`. If your headers differ, edit the matching file in `profiles/`, or the
column rules panel on the page.

## Check these before using real data

- `03/04/2024` is read as 4 March and `03-04-2024` as 3 April. If your files
  differ, reorder `KNOWN_FORMATS` in `src/cleaning/dates.py`.
- Phone numbers without a country code are given `+91` (India).
- Agree the rules with the data owner first, using the
  [rules sheet](docs/rules-sheet.md).

## Tech and layout

Python, pandas, openpyxl, Streamlit and pytest.

```
app.py              Streamlit page
ui.py               page styles and sections
clean_cli.py        command-line version
start_app.bat       double-click launcher for Windows
profiles/           column rules for each file type
src/cleaning/       the cleaning rules and pipeline
data/               made-up sample files (no real customer data)
scripts/            sample data generator
tests/              pytest suite
docs/               screenshots, sample output, rules sheet
```

## Tests

```powershell
pytest tests -v
```

The tests cover each rule, the full pipeline and these targets: no rows lost,
all exact duplicates removed, one date format in the clean sheet, and 10,000
rows cleaned in under 30 seconds.

See the [change log](CHANGELOG.md) for version history.

## Contributing and licence

- [Contributing guide](CONTRIBUTING.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Security policy](SECURITY.md)
- Released under the [MIT License](LICENSE).
