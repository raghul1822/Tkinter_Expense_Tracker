# Tkinter_Expense_Tracker

A desktop expense tracker built with Python and Tkinter. Add expenses with validated amounts and dates, filter by category, delete entries, and export everything to CSV. Money is stored as integer cents in SQLite, and the core logic is covered by pytest. CI runs ruff and pytest on every push. Data is stored in SQLite at `~/.expense_tracker/expenses.db`.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Run

```bash
python -m expense_tracker
```

On WSL, Tkinter ships separately: `sudo apt install python3-tk`. The window appears only if WSLg is available (Windows 11, or Windows 10 with an X server). If it isn't, run the app with Windows Python instead.

## Test and lint

```bash
pytest -q
ruff check .
```

## Layout

- `models.py`: dataclass and input parsing (money is stored as integer cents)
- `db.py`: all SQL
- `export.py`: CSV export
- `app.py`: Tkinter UI, which calls the repository and never writes SQL