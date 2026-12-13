from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Self

from .models import Expense

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    spent_on     TEXT    NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    category     TEXT    NOT NULL,
    note         TEXT    NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses (category);
"""


class ExpenseRepository:
    """All SQL lives here. The GUI never writes queries."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def close(self) -> None:
        self._conn.close()

    def add(self, spent_on: date, amount_cents: int, category: str, note: str = "") -> int:
        with self._conn:  # commits on success, rolls back on error
            cur = self._conn.execute(
                "INSERT INTO expenses (spent_on, amount_cents, category, note) VALUES (?, ?, ?, ?)",
                (spent_on.isoformat(), amount_cents, category, note),
            )
        return int(cur.lastrowid or 0)

    def fetch(self, category: str | None = None) -> list[Expense]:
        sql = "SELECT id, spent_on, amount_cents, category, note FROM expenses"
        params: tuple[str, ...] = ()
        if category:
            sql += " WHERE category = ?"
            params = (category,)
        sql += " ORDER BY spent_on DESC, id DESC"
        return [self._row_to_expense(row) for row in self._conn.execute(sql, params)]

    def delete(self, expense_id: int) -> bool:
        with self._conn:
            cur = self._conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cur.rowcount > 0

    @staticmethod
    def _row_to_expense(row: sqlite3.Row) -> Expense:
        return Expense(
            id=row["id"],
            spent_on=date.fromisoformat(row["spent_on"]),
            amount_cents=row["amount_cents"],
            category=row["category"],
            note=row["note"],
        )