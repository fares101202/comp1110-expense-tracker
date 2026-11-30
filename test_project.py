"""Check Fares's expense input validation."""

import pytest

import project

from project import parse_amount, validate_category


def test_parse_amount():
    """Check exact cents, whitespace, small amounts, and invalid input."""
    valid_amounts = {
        "4": 400,
        "4.5": 450,
        "4.50": 450,
        " 4.50 ": 450,
        "0.01": 1,
        "0.10": 10,
        "0.29": 29,
        "0004.50": 450,
        "90071992547409.93": 9007199254740993,
    }
    for text, expected in valid_amounts.items():
        assert parse_amount(text) == expected

    invalid_amounts = [
        "", " ", "0", "0.00", "-1", "+1", "abc", "4.", ".50",
        "1.001", "4.500", "1.2.3", "NaN", "Infinity", "1e2", "$4",
        "1,000", "4 .50", "4. 50",
    ]
    for text in invalid_amounts:
        with pytest.raises(ValueError):
            parse_amount(text)


def test_validate_category():
    """Check every category, normalized input, and rejected choices."""
    for category in ("Food", "Transport", "School", "Other"):
        assert validate_category(category) == category
        assert validate_category(category.upper()) == category
        assert validate_category(" " + category.lower() + " ") == category

    for text in ("", " ", "Shopping", "Foods", "1", "Food Transport"):
        with pytest.raises(ValueError):
            validate_category(text)


def test_format_expense():  # Test Areej's readable display.
    """Display the description, category, and exact dollar amount."""
    record = {  # Make one example expense.
        "description": "Snack",  # Its description.
        "category": "Food",  # Its category.
        "amount_cents": 450,  # Its cost in cents.
    }  # Finish the example dictionary.
    assert project.format_expense(record) == "[Food] Snack - $4.50"  # Check.
    record["amount_cents"] = 1  # Change the example to one cent.
    assert project.format_expense(record) == "[Food] Snack - $0.01"  # Pad 0.


def test_load_expenses(tmp_path):  # pytest supplies a temporary folder.
    """Load valid CSV data and reject missing fields or damaged data."""
    path = tmp_path / "expenses.csv"  # Build a test filename in that folder.
    assert project.load_expenses(path) == []  # A missing file starts empty.
    header = "description,category,amount_cents\n"  # Expected first CSV line.
    path.write_text(  # Create a valid CSV in the test folder.
        header + "Bus,Transport,300\n", encoding="utf-8"  # Header and row.
    )  # Finish writing the test file.
    records = project.load_expenses(path)  # Load the CSV just written.
    assert len(records) == 1  # There should be exactly one expense.
    assert records[0]["description"] == "Bus"  # Check the description.
    assert records[0]["category"] == "Transport"  # Check the category.
    assert records[0]["amount_cents"] == 300  # Check integer cents.
    bad_rows = [  # Make examples that must not be accepted.
        "Bus,Food,abc", "Bus,Travel,300", "Bus,Food,0",  # Bad field values.
        ",Food,100", "Bus,Food", "Bus,Food,100,extra",  # Blank or wrong count.
    ]  # Finish the list of invalid examples.
    for row in bad_rows:  # Try each invalid expense separately.
        path.write_text(header + row + "\n", encoding="utf-8")  # Write it.
        with pytest.raises(ValueError):  # Loading must reject it.
            project.load_expenses(path)  # Attempt that invalid file.
    path.write_text("wrong,header\n", encoding="utf-8")  # Wrong first line.
    with pytest.raises(ValueError):  # The header must also be checked.
        project.load_expenses(path)  # Reject the wrong header.


def test_save_expenses(tmp_path):  # Use a temporary folder for test data.
    """Save and reload quoted text without accepting invalid records."""
    path = tmp_path / "expenses.csv"  # Choose a disposable test file.
    records = [{  # A list holding one example expense dictionary.
        "description": 'Lunch, "large"',  # Include commas and quotes.
        "category": "Food",  # Use an allowed category.
        "amount_cents": 450,  # Save integer cents.
    }]  # Close the dictionary and the containing list.
    project.save_expenses(records, path)  # Write the records to CSV.
    assert project.load_expenses(path) == records  # Check the full round trip.
    previous = path.read_bytes()  # Remember the original file contents.
    records[0]["amount_cents"] = -1  # Make the in-memory example invalid.
    with pytest.raises(ValueError):  # Invalid records must not be saved.
        project.save_expenses(records, path)  # Attempt the bad save.
    assert path.read_bytes() == previous  # The old file must remain intact.
    assert not (tmp_path / "expenses.csv.tmp").exists()  # No spare is left.


def test_total_spending():  # Test Sidney's overall total.
    """Add all costs, including an empty list and a one-cent expense."""
    expenses = [  # Only the amount field is needed by this function.
        {"amount_cents": 450},  # First amount.
        {"amount_cents": 200},  # Second amount.
        {"amount_cents": 300},  # Third amount.
    ]  # Finish the sample list.
    assert project.total_spending(expenses) == 950  # 450 + 200 + 300.
    assert project.total_spending([]) == 0  # An empty list totals zero.
    assert project.total_spending([{"amount_cents": 1}]) == 1  # One cent.


def test_category_totals():  # Test Sidney's separate category totals.
    """Combine repeated categories and keep unused categories at zero."""
    expenses = [  # Use two Food expenses and one Transport expense.
        {"category": "Food", "amount_cents": 450},  # First Food expense.
        {"category": "Food", "amount_cents": 200},  # Second Food expense.
        {"category": "Transport", "amount_cents": 300},  # Transport expense.
    ]  # Finish the example list.
    totals = project.category_totals(expenses)  # Calculate the dictionary.
    assert totals["Food"] == 650  # Both Food amounts were combined.
    assert totals["Transport"] == 300  # Only one Transport amount.
    assert totals["School"] == 0  # Keep a category without expenses.
    assert totals["Other"] == 0  # Keep the other unused category too.
    empty = project.category_totals([])  # Calculate with no records.
    expected = {"Food": 0, "Transport": 0, "School": 0, "Other": 0}  # Zeros.
    assert empty == expected  # Every unused category stays at zero.


def test_filter_by_category():  # Test Sidney's matching-record selection.
    """Normalize the choice and keep the original list unchanged."""
    expenses = [  # Make two records in different categories.
        {"category": "Food", "amount_cents": 450},  # A matching record.
        {"category": "Transport", "amount_cents": 300},  # A non-match.
    ]  # Finish the source list.
    matches = project.filter_by_category(expenses, " food ")  # Select Food.
    assert matches == [expenses[0]]  # Only the first record matches.
    assert project.filter_by_category(expenses, "School") == []  # No matches.
    assert len(expenses) == 2  # Filtering did not delete original records.
    assert project.total_spending(expenses) == 750  # The full total is intact.
    with pytest.raises(ValueError):  # An invalid category should be rejected.
        project.filter_by_category(expenses, "Travel")  # Try an unknown name.
