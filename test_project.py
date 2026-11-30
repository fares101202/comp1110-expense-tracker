"""One easy-to-read test for each of the nine required functions."""

import pytest  # Check that bad input raises an expected error.
import project  # Use functions from project.py without starting its menu.


def test_parse_amount():  # Test Fares's amount conversion.
    """Convert valid text exactly and reject invalid amounts."""
    assert project.parse_amount("4") == 400  # Four dollars is 400 cents.
    assert project.parse_amount("4.5") == 450  # One decimal digit is allowed.
    assert project.parse_amount(" 4.50 ") == 450  # Outer spaces are ignored.
    assert project.parse_amount("0.01") == 1  # One cent stays exact.
    assert project.parse_amount("0.29") == 29  # Avoid floating point rounding.
    bad_amounts = [  # These inputs must all be rejected.
        "", "0", "-1", "abc", "1.234", "4.", ".5", "1.2.3",  # Bad examples.
    ]  # Finish the list.
    for amount in bad_amounts:  # Try every invalid example.
        with pytest.raises(ValueError):  # The next line must raise this error.
            project.parse_amount(amount)  # Check rejection of this amount.


def test_validate_category():  # Test Fares's category check.
    """Standardize valid categories and reject unknown categories."""
    for category in project.CATEGORIES:  # Try all four allowed names.
        assert project.validate_category(category) == category  # Keep case.
    assert project.validate_category(" food ") == "Food"  # Normalize text.
    with pytest.raises(ValueError):  # An unknown category must fail.
        project.validate_category("Travel")  # This name is not allowed.


def test_add_expense():  # Test Fares's expense creation.
    """Add a checked dictionary and reject invalid entries."""
    expenses = []  # Start with no records.
    record = project.add_expense(  # Ask for one normalized record.
        expenses, " Lunch ", " food ", "4.50"  # Supply list and fields.
    )  # Keep the returned record for checking.
    expected = {  # Describe the exact record that should be created.
        "description": "Lunch",  # Outer description spaces are removed.
        "category": "Food",  # The category uses standard spelling.
        "amount_cents": 450,  # Money is stored as an integer.
    }  # Finish the expected dictionary.
    assert record == expected  # Check the returned record.
    assert expenses == [expected]  # Check that it was added to the list.
    with pytest.raises(ValueError):  # Blank descriptions must fail.
        project.add_expense(expenses, " ", "Food", "1")  # Try a blank one.
    with pytest.raises(ValueError):  # Unknown categories must fail.
        project.add_expense(expenses, "Bus", "Travel", "1")  # Try a bad name.
    with pytest.raises(ValueError):  # Zero amounts must fail.
        project.add_expense(expenses, "Bus", "Food", "0")  # Try zero dollars.
    assert expenses == [expected]  # None of the failed entries were added.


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
