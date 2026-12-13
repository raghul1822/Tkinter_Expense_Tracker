import csv
from datetime import date

from expense_tracker.export import export_csv
from expense_tracker.models import Expense


def test_export_writes_header_and_rows(tmp_path) -> None:
    out = tmp_path / "out.csv"
    rows = [Expense(1, date(2026, 12, 1), 1250, "Food", "lunch, large")]

    assert export_csv(rows, out) == 1

    with open(out, newline="", encoding="utf-8") as f:
        data = list(csv.reader(f))
    assert data[0] == ["date", "category", "amount", "note"]
    assert data[1] == ["2026-12-01", "Food", "12.50", "lunch, large"]