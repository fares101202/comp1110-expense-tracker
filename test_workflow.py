"""Extra checks for complete menu sessions and safe saving."""

import pytest

import project


def test_save_replacement_failure(tmp_path, monkeypatch):
    """A failed replacement leaves the old file and removes the spare file."""
    path = tmp_path / "expenses.csv"
    records = [{
        "description": "Bus", "category": "Transport", "amount_cents": 300,
    }]
    project.save_expenses(records, path)
    previous = path.read_bytes()

    def fail_replace(source, destination):
        """Simulate an operating-system failure while replacing a file."""
        raise OSError("Cannot replace file")

    monkeypatch.setattr(project.os, "replace", fail_replace)
    with pytest.raises(OSError):
        project.save_expenses([], path)
    assert path.read_bytes() == previous
    assert not (tmp_path / "expenses.csv.tmp").exists()


def test_amount_edge_cases():
    """Keep the original exact-money checks after simplifying the parser."""
    assert project.parse_amount("0004.50") == 450
    assert project.parse_amount("90071992547409.93") == 9007199254740993
    for amount in [" ", "0.00", "+1", "4.500", "NaN", "Infinity", "1e2",
                   "$4", "1,000", "4 .50", "4. 50"]:
        with pytest.raises(ValueError):
            project.parse_amount(amount)


def test_sections_together(tmp_path):
    """Create, save, reload, filter, and total the same records."""
    records = []
    project.add_expense(records, "Sandwich", "Food", "4.50")
    project.add_expense(records, "Snack", "Food", "2.00")
    project.add_expense(records, "Bus", "Transport", "3.00")
    path = tmp_path / "expenses.csv"
    project.save_expenses(records, path)
    loaded = project.load_expenses(path)
    assert loaded == records
    assert project.total_spending(loaded) == 950
    food = project.filter_by_category(loaded, "Food")
    assert project.total_spending(food) == 650
    assert project.category_totals(loaded)["Transport"] == 300


def test_tracker_persists_additions(tmp_path):
    """The class saves an addition and a new instance loads it."""
    path = tmp_path / "expenses.csv"
    tracker = project.ExpenseTracker(path)
    assert tracker.expenses == []
    record = tracker.add(" Lunch ", " food ", "4.50")
    assert tracker.expenses == [record]
    assert project.ExpenseTracker(path).expenses == [record]


def test_tracker_failed_addition(tmp_path, monkeypatch):
    """Rejected input or a failed save leaves memory and disk unchanged."""
    path = tmp_path / "expenses.csv"
    tracker = project.ExpenseTracker(path)
    tracker.add("Bus", "Transport", "3")
    previous = path.read_bytes()
    records = tracker.expenses[:]
    with pytest.raises(ValueError):
        tracker.add("Snack", "Food", "-1")

    def fail_save(expenses, filename):
        """Simulate a permission error before replacing the saved file."""
        raise PermissionError("Read-only folder")

    monkeypatch.setattr(project, "save_expenses", fail_save)
    with pytest.raises(PermissionError):
        tracker.add("Snack", "Food", "1")
    assert tracker.expenses == records
    assert path.read_bytes() == previous


def test_main(tmp_path, monkeypatch, capsys):
    """Use every menu feature and verify saved records survive a restart."""
    answers = iter([
        "1", "Sandwich", "food", "4.50",
        "1", "Snack", "Food", "2.00",
        "1", "Bus", "Transport", "3.00",
        "2", "3", "4", "5", " food ", "5", "School", "0",
    ])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    path = tmp_path / "expenses.csv"
    project.main(path)
    output = capsys.readouterr().out
    assert "Saved: [Food] Sandwich - $4.50" in output
    assert "[Transport] Bus - $3.00" in output
    assert "Total spending: $9.50" in output
    assert "Food: $6.50" in output
    assert "Transport: $3.00" in output
    assert "School: $0.00" in output
    assert "Filtered total: $6.50" in output
    assert "No expenses in that category." in output
    assert "Filtered total: $0.00" in output
    assert len(project.load_expenses(path)) == 3

    answers = iter(["3", "0"])
    project.main(path)
    output = capsys.readouterr().out
    assert "Loaded 3 expense(s)." in output
    assert "Total spending: $9.50" in output


def test_main_invalid_input(tmp_path, monkeypatch, capsys):
    """Bad menu choices, entries, and filters allow another menu action."""
    answers = iter([
        "wrong", "2", "3", "4", "5", "Travel",
        "1", " ", "Food", "4", "1", "Snack", "Food", "-2", "0",
    ])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    path = tmp_path / "expenses.csv"
    project.main(path)
    output = capsys.readouterr().out
    assert "Choose 0, 1, 2, 3, 4, or 5." in output
    assert "No expenses yet." in output
    assert "Total spending: $0.00" in output
    assert "Error: Choose Food, Transport, School, or Other." in output
    assert "Error: Enter a description." in output
    assert output.count("Error:") == 3
    assert not path.exists()


@pytest.mark.parametrize("contents", [b"wrong,header\n", b"\xff\xfe"])
def test_main_damaged_file(tmp_path, monkeypatch, capsys, contents):
    """An unreadable file stops startup before prompting or overwriting."""
    path = tmp_path / "expenses.csv"
    path.write_bytes(contents)

    def unexpected_input(prompt):
        """Fail if the application offers a menu after an unsafe load."""
        pytest.fail("Input requested after loading failed")

    monkeypatch.setattr("builtins.input", unexpected_input)
    project.main(path)
    assert "Your file was not changed" in capsys.readouterr().out
    assert path.read_bytes() == contents


def test_main_unreadable_file(tmp_path, monkeypatch, capsys):
    """A filesystem error is reported without starting an empty session."""
    def fail_load(filename):
        """Simulate a file that the user cannot read."""
        raise PermissionError("Cannot read file")

    monkeypatch.setattr(project, "load_expenses", fail_load)
    project.main(tmp_path / "expenses.csv")
    assert "Cannot open expense data" in capsys.readouterr().out


def test_main_save_failure(tmp_path, monkeypatch, capsys):
    """An unsuccessful addition is not included in a later menu total."""
    answers = iter(["1", "Snack", "Food", "1", "3", "0"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    def fail_save(expenses, filename):
        """Simulate a full disk."""
        raise OSError("Disk full")

    monkeypatch.setattr(project, "save_expenses", fail_save)
    path = tmp_path / "expenses.csv"
    project.main(path)
    output = capsys.readouterr().out
    assert "Error: Disk full" in output
    assert "Total spending: $0.00" in output
    assert not path.exists()


@pytest.mark.parametrize("interruption", [EOFError, KeyboardInterrupt])
def test_main_interrupted_entry(tmp_path, monkeypatch, capsys, interruption):
    """Interrupted input keeps earlier saves and discards a partial entry."""
    answers = iter(["1", "Bus", "Transport", "3", "1", "Snack"])

    def interrupted_input(prompt):
        """End input partway through the second expense."""
        try:
            return next(answers)
        except StopIteration:
            raise interruption from None

    monkeypatch.setattr("builtins.input", interrupted_input)
    path = tmp_path / "expenses.csv"
    project.main(path)
    assert "Session ended" in capsys.readouterr().out
    assert project.load_expenses(path) == [{
        "description": "Bus", "category": "Transport", "amount_cents": 300,
    }]
