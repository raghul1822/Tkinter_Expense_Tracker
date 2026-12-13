from datetime import date

import pytest

from expense_tracker.models import format_cents, parse_amount, parse_date


@pytest.mark.parametrize(
    ("text", "cents"),
    [("12.5", 1250), ("0.99", 99), ("100", 10000), ("  3.10 ", 310)],
)
def test_parse_amount_accepts_valid_input(text: str, cents: int) -> None:
    assert parse_amount(text) == cents


@pytest.mark.parametrize("text", ["", "abc", "-5", "0", "1.234", "NaN"])
def test_parse_amount_rejects_invalid_input(text: str) -> None:
    with pytest.raises(ValueError):
        parse_amount(text)


def test_parse_date_accepts_iso_format() -> None:
    assert parse_date("2026-12-13") == date(2026, 12, 13)


def test_parse_date_rejects_other_formats() -> None:
    with pytest.raises(ValueError):
        parse_date("13/12/2026")


def test_format_cents() -> None:
    assert format_cents(1205) == "12.05"