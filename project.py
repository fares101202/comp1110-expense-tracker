"""Expense input checks, CSV storage, and readable expense records."""

import csv
import os
import tempfile


CATEGORIES = ("Food", "Transport", "School", "Other")


def parse_amount(text):
    """Return positive dollar input as whole cents, or raise ValueError."""
    whole, decimal_point, fraction = text.strip().partition(".")
    if not whole.isdecimal():
        raise ValueError("Enter a positive dollar amount, such as 4.50.")
    if decimal_point and (not fraction.isdecimal() or len(fraction) > 2):
        raise ValueError("Use one or two digits after the decimal point.")

    cents = int(whole) * 100
    if decimal_point:
        cents += int(fraction.ljust(2, "0"))
    if cents == 0:
        raise ValueError("The amount must be greater than zero.")
    return cents


def validate_category(text):
    """Return a standard category name, or raise ValueError."""
    choice = text.strip().lower()
    for category in CATEGORIES:
        if choice == category.lower():
            return category
    raise ValueError("Choose Food, Transport, School, or Other.")


def format_expense(expense):  # Receive one expense dictionary.
    """Return a readable expense line with dollars and cents."""
    cents = expense["amount_cents"]  # Read the saved integer cost.
    dollars = cents // 100  # Find the whole dollars: 450 // 100 is 4.
    remainder = cents % 100  # Find leftover cents: 450 % 100 is 50.
    amount = f"${dollars}.{remainder:02d}"  # Show two cents digits, even 01.
    category = expense["category"]  # Read the saved category.
    description = expense["description"]  # Read the saved description.
    return f"[{category}] {description} - {amount}"  # Return the whole line.


def load_expenses(filename="expenses.csv"):  # Use this file unless changed.
    """Read CSV records; a missing file starts an empty list."""
    records = []  # Start the list that will hold loaded records.
    fields = ["description", "category", "amount_cents"]  # Expected header.
    try:  # Attempt file reading; handle missing or damaged data below.
        with open(filename, encoding="utf-8", newline="") as file:  # Open it.
            reader = csv.reader(file, strict=True)  # Read proper CSV rows.
            if next(reader, None) != fields:  # Read and check the first row.
                raise ValueError("Invalid CSV header.")  # Stop unsafe loading.
            for row in reader:  # Read each remaining row as a list of text.
                if len(row) != 3:  # Each expense needs exactly three fields.
                    raise ValueError("Invalid CSV row.")  # Reject that row.
                description = row[0].strip()  # First field: description.
                category = validate_category(row[1])  # Second: valid category.
                cents = int(row[2])  # Convert saved cents to an integer.
                if description == "" or cents <= 0:  # Check loaded values.
                    raise ValueError("Invalid CSV expense.")  # Reject them.
                record = {  # Rebuild the same dictionary shape used in memory.
                    "description": description,  # Save the loaded description.
                    "category": category,  # Save the checked category.
                    "amount_cents": cents,  # Save the integer cents.
                }  # Finish this record.
                records.append(record)  # Add it to the loaded list.
    except FileNotFoundError:  # The file has not been created yet.
        return []  # A new tracker starts with no expenses.
    except csv.Error:  # CSV punctuation, such as quotes, is damaged.
        raise ValueError("Damaged CSV file.")  # Report a readable error.
    return records  # Return all records after successful loading.


def save_expenses(expenses, filename="expenses.csv"):  # Receive list and file.
    """Check records and replace the saved file after a successful write."""
    rows = []  # Prepare checked rows before opening any output file.
    for expense in expenses:  # Check each expense that will be saved.
        description = expense["description"].strip()  # Read its description.
        category = validate_category(expense["category"])  # Validate category.
        cents = expense["amount_cents"]  # Read the stored cents.
        if type(cents) is not int or cents <= 0:  # Require positive integers.
            raise ValueError("Invalid saved amount.")  # Reject bad cents.
        if description == "":  # Do not save a blank description.
            raise ValueError("Invalid saved description.")  # Reject it.
        rows.append([description, category, cents])  # Put fields in CSV order.
    fields = ["description", "category", "amount_cents"]  # CSV header.
    temporary = str(filename) + ".tmp"  # Use a spare file nearby.
    try:  # Clean up the spare file even if writing or replacing fails.
        with open(  # Open the spare file for writing.
            temporary, "w", encoding="utf-8", newline=""  # File and options.
        ) as file:  # Automatically close the file when the block finishes.
            writer = csv.writer(file)  # Write CSV into the spare file.
            writer.writerow(fields)  # Write the header once.
            writer.writerows(rows)  # Write all checked expense rows.
        os.replace(temporary, filename)  # After closing, replace the old file.
    finally:  # This cleanup runs whether saving succeeds or fails.
        if os.path.exists(temporary):  # Check for a leftover spare.
            os.remove(temporary)  # Remove that spare; leave the old CSV alone.


def main():
    """Let the user try the expense amount and category checks."""
    print("Expense tracker input check")
    try:
        cents = parse_amount(input("Amount in dollars: "))
        category = validate_category(input("Category: "))
    except ValueError as error:
        print(f"Invalid expense: {error}")
        return

    dollars = cents // 100
    remainder = cents % 100
    print(f"Valid expense input: {category} - ${dollars}.{remainder:02d}")


def total_spending(expenses):  # Receive the list of expense dictionaries.
    """Add every expense amount and return total cents."""
    total = 0  # Start at zero before the loop, including for an empty list.
    for expense in expenses:  # Visit each expense once.
        total = total + expense["amount_cents"]  # Add its cost to the total.
    return total  # Return after the loop has included every expense.


def category_totals(expenses):  # Receive the full expense list.
    """Return total cents for each of the four categories."""
    totals = {"Food": 0, "Transport": 0, "School": 0, "Other": 0}  # All zero.
    for expense in expenses:  # Visit each record.
        category = expense["category"]  # Find the record's category.
        cents = expense["amount_cents"]  # Read its cost.
        totals[category] = totals[category] + cents  # Increase that category.
    return totals  # Return the dictionary, including categories still at zero.


def filter_by_category(expenses, category):  # Receive a list and a category.
    """Return a new list containing only the chosen category."""
    category = validate_category(category)  # Standardize or reject the choice.
    matches = []  # Build a separate list instead of changing the original.
    for expense in expenses:  # Examine every record.
        if expense["category"] == category:  # Check whether it matches.
            matches.append(expense)  # Include that record in the new list.
    return matches  # Give back the matching list, which may be empty.


if __name__ == "__main__":
    main()
