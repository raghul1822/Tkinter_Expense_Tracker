from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True, slots=True)
class Expense:
    id: int
    spent_on: date
    amount_cents: int
    category: str
    note: str


def parse_date(text: str) -> date:
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        raise ValueError("Date must look like YYYY-MM-DD") from None


def parse_amount(text: str) -> int:
    """Convert user input like '12.50' to integer cents. Money is never stored as float."""
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        raise ValueError("Amount must be a number, e.g. 12.50") from None
    if not value.is_finite() or value <= 0:
        raise ValueError("Amount must be greater than zero")
    cents = value * 100
    if cents != cents.to_integral_value():
        raise ValueError("Amount can have at most two decimal places")
    return int(cents)


def format_cents(cents: int) -> str:
    return f"{Decimal(cents) / 100:.2f}"