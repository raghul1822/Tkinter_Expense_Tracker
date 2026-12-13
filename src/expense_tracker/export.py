from __future__ import annotations

import csv
from collections.abc import Iterable
from pathlib import Path

from .models import Expense, format_cents


def export_csv(expenses: Iterable[Expense], path: str | Path) -> int:
    """Write expenses to a CSV file. Returns the number of data rows written."""
    count = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "category", "amount", "note"])
        for e in expenses:
            writer.writerow([e.spent_on.isoformat(), e.category, format_cents(e.amount_cents), e.note])
            count += 1
    return count