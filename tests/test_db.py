import sqlite3
from datetime import date

import pytest

from expense_tracker.db import ExpenseRepository


def test_add_and_fetch_round_trip() -> None:
    with ExpenseRepository(":memory:") as repo:
        new_id = repo.add(date(2026, 12, 1), 1250, "Food", "lunch")
        rows = repo.fetch()
        assert len(rows) == 1
        assert rows[0].id == new_id
        assert rows[0].spent_on == date(2026, 12, 1)
        assert rows[0].amount_cents == 1250
        assert rows[0].note == "lunch"


def test_fetch_filters_by_category() -> None:
    with ExpenseRepository(":memory:") as repo:
        repo.add(date(2026, 12, 1), 100, "Food")
        repo.add(date(2026, 12, 2), 200, "Bills")
        assert [e.category for e in repo.fetch("Bills")] == ["Bills"]


def test_fetch_returns_newest_first() -> None:
    with ExpenseRepository(":memory:") as repo:
        repo.add(date(2026, 1, 1), 100, "Food")
        repo.add(date(2026, 3, 1), 100, "Food")
        repo.add(date(2026, 2, 1), 100, "Food")
        assert [e.spent_on.month for e in repo.fetch()] == [3, 2, 1]


def test_delete_reports_whether_a_row_was_removed() -> None:
    with ExpenseRepository(":memory:") as repo:
        new_id = repo.add(date(2026, 1, 1), 100, "Food")
        assert repo.delete(new_id) is True
        assert repo.delete(new_id) is False


def test_database_rejects_non_positive_amounts() -> None:
    with ExpenseRepository(":memory:") as repo:
        with pytest.raises(sqlite3.IntegrityError):
            repo.add(date(2026, 1, 1), 0, "Food")


def test_data_persists_across_connections(tmp_path) -> None:
    db_file = tmp_path / "expenses.db"
    with ExpenseRepository(db_file) as repo:
        repo.add(date(2026, 1, 1), 500, "Health")
    with ExpenseRepository(db_file) as repo:
        assert len(repo.fetch()) == 1