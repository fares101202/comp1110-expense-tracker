"""Preserve checks for the original storage import names."""

from expenses import format_expense, load_expenses, save_expenses


def test_format_expense():
    """The compatibility import formats an expense in dollars and cents."""
    expense = {
        "description": "Coffee", "category": "Food", "amount_cents": 450,
    }
    assert format_expense(expense) == "[Food] Coffee - $4.50"


def test_load_missing_file(tmp_path):
    """A missing file returns an empty list without creating a file."""
    path = tmp_path / "missing.csv"
    assert load_expenses(path) == []
    assert not path.exists()


def test_save_and_load_expenses(tmp_path):
    """The original imports round-trip a record in an isolated folder."""
    path = tmp_path / "expenses.csv"
    records = [{
        "description": "Bus ticket",
        "category": "Transport",
        "amount_cents": 275,
    }]
    save_expenses(records, path)
    assert load_expenses(path) == records
