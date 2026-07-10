# Personal Expense Tracker (CLI)

A basic-to-intermediate Python project that tracks expenses, stores them in
a local SQLite database, and generates spending analytics and charts.
No frontend — everything runs from the terminal.

## What it demonstrates

| Concept | Where |
|---|---|
| SQLite (via `sqlite3`) | `database.py` |
| Context managers | `database.py` (`get_connection`) |
| Dataclasses + type hints | `models.py` |
| Custom exceptions | `models.py` (`ValidationError`) |
| pandas (groupby, resampling, aggregation) | `analytics.py` |
| matplotlib (pie chart, line/trend chart) | `analytics.py` |
| argparse with subcommands | `main.py` |
| `rich` for pretty terminal tables/colors | `main.py` |

## Project structure

```
expense_tracker/
├── main.py          # CLI entry point (argparse)
├── database.py       # SQLite persistence layer
├── models.py         # Expense dataclass + validation
├── analytics.py       # pandas/matplotlib analysis
├── requirements.txt
├── expenses.db         # created automatically on first run
└── charts/             # generated PNGs land here
```

## Setup

```bash
pip install -r requirements.txt
```

## Usage

Add an expense:
```bash
python main.py add --date 2026-07-10 --category food --amount 250 --desc "Lunch"
```
(`--date` is optional and defaults to today.)

List expenses:
```bash
python main.py list
python main.py list --category food
```

Delete an expense:
```bash
python main.py delete 3
```

Show a summary (category breakdown, monthly totals, top 5 expenses):
```bash
python main.py summary
```

Generate charts (saved to `charts/`):
```bash
python main.py plot
```

Set a monthly budget per category and check it:
```bash
python main.py budget set --category food --limit 5000
python main.py budget check
```

## Valid categories

`food, transport, rent, utilities, entertainment, education, health, shopping, other`

## Ideas to extend it (good next steps for practice)

- Add a `--month` filter to `summary` and `plot`
- Export expenses to CSV/Excel (`pandas.DataFrame.to_csv`)
- Add recurring expenses (e.g. rent auto-added monthly)
- Add unit tests with `pytest` for `models.py` validation
- Swap SQLite for PostgreSQL to practice a "real" DB
- Wrap it in a simple Streamlit UI later (kept out here since you wanted pure Python/backend)
