# Contributing

Bug reports, ideas and pull requests are welcome. Please follow the
[code of conduct](CODE_OF_CONDUCT.md). Report security problems as described in
the [security policy](SECURITY.md), not in a public issue.

## Reporting a bug

Open an issue with what you did, what you expected and what happened. A small
made-up example of the input rows helps most. Never attach real data.

## Setting up

You need Python 3.12 or newer.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

## Making a change

1. Fork the repository and create a branch for one change.
2. Add or update a test. Cleaning rules live in `src/cleaning/`.
3. Run the tests.
4. Add a line to [CHANGELOG.md](CHANGELOG.md).
5. Open a pull request that says what changed and why.

## Rules the project keeps

- Never change the original input file.
- Never drop or guess a value that cannot be fixed. Flag the row.
- Record every edit in the Changes sheet.
- Sample data must be made up.

By contributing, you agree that your work is released under the
[MIT License](LICENSE).
