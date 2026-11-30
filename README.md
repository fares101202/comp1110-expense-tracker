# COMP 1110 Expense Tracker

#### Video demo: recording pending
#### Team: Fares Hafiz, Areej Moiz, Sidney Mostowy — COMP 1110, Fall 2026
#### Repository: https://github.com/fares101202/comp1110-expense-tracker

## Description

This is a small Python program for keeping track of everyday student expenses.
Enter a description, category, and dollar amount. The menu lets you add an
expense, view everything entered, see total spending, see totals by category,
or show expenses in one category. Categories are Food, Transport, School, and
Other. Choose 0 to exit.

Each accepted expense is saved immediately. Opening the program again loads
the saved records, so there is no separate save step to remember. Invalid
amounts, blank descriptions, and unknown categories produce an explanation
and return to the menu. A missing file means a new tracker. An unreadable or
damaged file stops startup so existing data cannot accidentally be overwritten.

## The files

`project.py` contains `main`, the `ExpenseTracker` class, and nine separate
functions. `parse_amount` converts dollars to cents, `validate_category`
standardizes a category, and `add_expense` creates a validated record.
`format_expense` produces a readable line. `load_expenses` and `save_expenses`
handle CSV storage. `total_spending`, `category_totals`, and
`filter_by_category` produce the summaries.

`test_project.py` has nine simple tests, one per assigned function.
`test_workflow.py` checks complete sessions, saving and reopening, damaged
files, failed saves, and interrupted entries. `expenses.py` keeps the
original storage imports working, and `test_expenses.py` checks those imports.
`requirements.txt` lists pytest for testing; the application itself only uses
Python's standard library. `data/sample_expenses.csv` contains three invented
expenses for demonstrations. `PRESENTATION.txt` gives the team a live
demonstration plan. The program and nine simple tests have inline comments
explaining each working line. Separate study packs contain each member's
section, worked examples, and practice questions.

## Design decisions

Each expense is a dictionary with `description`, `category`, and `amount_cents`.
A list keeps the records in entry order. Dictionaries make the three fields
easy to read and use the same names as the CSV columns. Money is stored as
integer cents: $4.50 becomes 450. This avoids floating point rounding during
addition. Dollar displays use integer division and a two-digit remainder.

The `ExpenseTracker` class keeps the filename and current records together.
Its add method works on a copy and saves that copy before accepting it in
memory. Saving writes a temporary file in the same folder, closes it, and
replaces the old file. If saving fails, the earlier file and in-memory list
remain unchanged. CSV handles descriptions containing commas and quotation
marks without inventing a custom file format.

## How to run it

Use Python 3.10 or newer. Open a terminal in this folder:

```text
python -m pip install -r requirements.txt
python project.py
```

On systems where Python is called `python3`, use that command instead.
`expenses.csv` is created in the current folder after the first successful
addition. Personal records are excluded from Git. Start in the project folder
each time to use the same file.

## How to run the tests

```text
python -m pytest test_project.py
python -m pytest
```

The complete suite has 25 passing cases. Tests use temporary folders and do
not change personal expenses. The sample totals are $9.50 overall, $6.50 for
Food, and $3.00 for Transport.

## Known limitations

This is a single-user tracker for one currency. The spare filename is fixed,
so only one running copy should write a CSV at a time. It has no dates, budgets,
editing, deletion, password protection, or support for simultaneous writers.
Back up important CSV files. The four categories are fixed.

## Individual responsibilities

The agreed division is Fares: amount validation, category validation, expense
creation, class, and menu integration; Areej: formatting and CSV loading and
saving; Sidney: overall totals, category totals, and filtering.

## Sources

- [Course specification](https://tru-cs.github.io/COMP_1110/final-project/): required structure and deliverables.
- [Python CSV documentation](https://docs.python.org/3/library/csv.html): reading and writing quoted fields.
- [Python temporary files](https://docs.python.org/3/library/tempfile.html) and [os.replace](https://docs.python.org/3/library/os.html#os.replace): replacing a file after writing.

## Study guides

Individual study packs are distributed privately to the team. Each pack has
START_HERE.txt, MY_CODE.py with inline explanations, three annotated tests,
worked examples, and practice questions with answers. All three use the
same published code and include the team presentation guide.
