from __future__ import annotations

from pathlib import Path

from .app import ExpenseApp
from .db import ExpenseRepository


def default_db_path() -> Path:
    path = Path.home() / ".expense_tracker" / "expenses.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def main() -> None:
    with ExpenseRepository(default_db_path()) as repo:
        ExpenseApp(repo).mainloop()


if __name__ == "__main__":
    main()