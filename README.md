# COMP 1110 Expense Tracker

#### Interactive app: https://aistudio.google.com/apps/9b484556-26b6-4780-9396-7577f986ad46?showPreview=true
#### Team: Fares Hafiz, Areej Moiz, Sidney Mostowy - COMP 1110, Fall 2026
#### Repository: https://github.com/fares101202/comp1110-expense-tracker

## Description

This program helps students record small everyday purchases and see where
their money goes. Enter a description, category and positive dollar amount
through the text menu. View all expenses, total spending, category totals,
or expenses in a chosen category. The fixed categories are Food, Transport,
School and Other.

Accepted entries are saved immediately and restored when the program opens
again. Invalid entries produce an explanation and return to the menu. A
missing data file starts an empty tracker. Damaged or unreadable data stops
startup so the program does not replace it with an empty file.

## The files

`project.py` contains the nine functions below, `ExpenseTracker`, and `main`.
`test_project.py` has a named test for each assigned function.
`test_workflow.py` checks complete sessions, reopening, failed saves, damaged
files and interrupted entries. `expenses.py` preserves the earlier storage
imports, checked by `test_expenses.py`.

`requirements.txt` lists pytest; the application uses Python's standard
library. `data/sample_expenses.csv` contains three invented examples.
`PRESENTATION.txt` is a practice walkthrough and code-explanation checklist.
Individual study packs are distributed privately.

## Design decisions

An expense is a dictionary with `description`, `category` and `amount_cents`.
These names match the CSV columns. A list preserves entry order. Integer
cents keep money additions exact: $4.50 becomes 450. Formatting uses whole
dollars and a two-digit cents remainder.

The original proposal described an Expense object. The final version uses
simple record dictionaries and an `ExpenseTracker` class to keep the current
list and filename together. Its add method updates a separate outer list,
saves it, then accepts it in memory. Saving validates records before writing
a temporary file and replacing the previous CSV. Python's CSV module handles
commas, quotation marks and newlines in descriptions.

## How to run it

Use Python 3.10 or newer, from this folder:

```text
python -m pip install -r requirements.txt
python project.py
```

Use `python3` where that is the installed command. Choose 0 to exit.
Accepted entries go into `expenses.csv` in the current working folder.
Personal expense files are excluded from Git.

## How to run the tests

```text
python -m pytest test_project.py
python -m pytest
```

The full suite has 25 passing cases. Tests use temporary data; they do not
edit personal expenses. The sample totals are $9.50 overall, $6.50 Food and
$3.00 Transport.

## Known limitations

This is a single-user, single-currency tracker with four categories. It has
no dates, editing, deletion, budgets or account security. The fixed spare
filename assumes one writer at a time. Back up important CSV files.
The browser app saves on the current device/browser. Use CSV export or its
text alternative to transfer records to Python or another browser.

## Individual contributions

- **Fares:** `parse_amount`, `validate_category`, `add_expense`, their checks,
  and `ExpenseTracker`/`main` integration and workflow tests.
- **Areej:** `format_expense`, `load_expenses`, `save_expenses`, and their tests.
- **Sidney:** `total_spending`, `category_totals`, `filter_by_category`, and
  their tests, integrated through pull requests.

## Sources

- [Course specification](https://tru-cs.github.io/COMP_1110/final-project/):
  structure and deliverables.
- [Python CSV documentation](https://docs.python.org/3/library/csv.html) and
  [os.replace](https://docs.python.org/3/library/os.html#os.replace): CSV
  handling and replacement after writing.
- ChatGPT: assistance with planning, Python code revisions, test cases,
  documentation and explanatory comments.
- Google AI Studio generated the browser app from project.py. Follow-up
  prompts added the CSV text input/output alternative and corrected CSV
  validation to match Python. No generated app source was edited by hand.
