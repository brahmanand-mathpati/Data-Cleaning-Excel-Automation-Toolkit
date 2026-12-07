# Change log

## 1.1.1

- The online demo no longer says files stay on your computer; it asks for
  made-up data instead.

## 1.1.0

- Stock and customer file types, detected from the column names.
- Changes sheet: row, column, before, after and reason for every edit.
- Flagged rows show their source row number and what is wrong.
- Problem list for a file before cleaning (`--problems-only`).
- Redesigned upload page.
- Rules moved from `settings.json` to `profiles/`.

## 1.0.0

- Cleaning rules for duplicates, dates, phone numbers, amounts, text case and
  missing values.
- Result workbook with Clean, Flagged and Report sheets.
- Streamlit upload page and command-line script.
- Column rules configurable in `settings.json`.
