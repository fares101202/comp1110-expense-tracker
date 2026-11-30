"""Track expenses with a menu, a list, and a CSV file."""

import csv  # Read and write comma-separated files.
import os  # Replace a saved file and remove a spare file.


CATEGORIES = ("Food", "Transport", "School", "Other")  # Allowed choices.


def parse_amount(text):  # Receive an amount typed as text.
    """Convert a positive dollar amount to whole cents."""
    parts = text.strip().split(".")  # Remove outer spaces; split at dots.
    if len(parts) > 2:  # More than one dot is invalid.
        raise ValueError("Use an amount like 4.50.")  # Report bad input.
    if not parts[0].isdecimal():  # The dollars must contain digits only.
        raise ValueError("Enter positive dollars.")  # Reject signs or words.
    fraction = "00"  # No dot means zero extra cents.
    if len(parts) == 2:  # A dot supplied a second part.
        fraction = parts[1]  # Read the digits after the dot.
        if not fraction.isdecimal():  # Reject an empty or non-digit part.
            raise ValueError("Enter cents after the dot.")  # Explain why.
        if len(fraction) > 2:  # Only two decimal places are allowed.
            raise ValueError("Use at most two decimal places.")  # Reject it.
        if len(fraction) == 1:  # For example, .5 means fifty cents.
            fraction = fraction + "0"  # Turn "5" into "50".
    cents = int(parts[0]) * 100 + int(fraction)  # Combine dollars and cents.
    if cents == 0:  # An expense must cost more than zero.
        raise ValueError("The amount must be above zero.")  # Reject zero.
    return cents  # Send the integer answer back to the caller.


def validate_category(text):  # Receive a category typed as text.
    """Return a standard category name or reject the input."""
    choice = text.strip().lower()  # Ignore outer spaces and capital letters.
    for category in CATEGORIES:  # Check each allowed category.
        if choice == category.lower():  # Compare both in lowercase.
            return category  # Return the standard spelling, such as Food.
    raise ValueError("Choose Food, Transport, School, or Other.")  # No match.


def add_expense(expenses, description, category, amount):  # Receive fields.
    """Validate the fields and append one expense dictionary."""
    description = description.strip()  # Remove spaces around the description.
    if description == "":  # A blank description is not useful.
        raise ValueError("Enter a description.")  # Reject the blank entry.
    category = validate_category(category)  # Check and standardize the name.
    cents = parse_amount(amount)  # Convert valid dollars to integer cents.
    record = {  # Start a dictionary for one expense.
        "description": description,  # Store what was bought.
        "category": category,  # Store its standard category.
        "amount_cents": cents,  # Store its cost as an integer.
    }  # Finish the dictionary.
    expenses.append(record)  # Put the checked record at the end of the list.
    return record  # Let the caller display the new record.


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


class ExpenseTracker:  # A class groups this file and its records together.
    """Keep the filename and list together and coordinate safe additions."""

    def __init__(self, filename="expenses.csv"):  # Run when making a tracker.
        """Remember the filename and load its saved records."""
        self.filename = filename  # Store this object's file location.
        self.expenses = load_expenses(filename)  # Load this object's records.

    def add(self, description, category, amount):  # Add through this tracker.
        """Accept an addition only after it saves successfully."""
        updated = self.expenses.copy()  # Try the addition on a separate list.
        record = add_expense(  # Validate and add to the proposed list.
            updated, description, category, amount  # Supply list and fields.
        )  # Keep the new record so the caller can display it.
        save_expenses(updated, self.filename)  # Save the proposed list first.
        self.expenses = updated  # Accept the successfully saved list.
        return record  # Return the accepted record for the menu to display.


def main(filename="expenses.csv"):  # Run the program using this data file.
    """Show the menu and connect input, storage, and summaries."""
    print("COMP 1110 Expense Tracker")  # Display the program title.
    try:  # First try to load existing records safely.
        tracker = ExpenseTracker(filename)  # Make the tracker object.
    except (OSError, ValueError, UnicodeError) as error:  # Loading failed.
        print("Cannot open expense data:", error)  # Explain the problem.
        print("Your file was not changed.")  # Confirm no saving took place.
        return  # Stop rather than overwrite unreadable data.

    print("Loaded", len(tracker.expenses), "expense(s).")  # Show record count.
    while True:  # Repeat until an exit or an interruption breaks the loop.
        print("\n1. Add an expense")  # The newline separates menu rounds.
        print("2. View all expenses")  # Display the list option.
        print("3. View total spending")  # Display the overall-total option.
        print("4. View totals by category")  # Offer category totals.
        print("5. Filter by category")  # Display the filter option.
        print("0. Exit")  # Display the exit option.
        try:  # Handle incorrect input without losing accepted expenses.
            choice = input("Choose an option: ").strip()  # Read a text choice.
            if choice == "0":  # The user chose to finish.
                print("Goodbye. All accepted expenses are saved.")  # Confirm.
                break  # Stop the repeating menu.
            elif choice == "1":  # The user wants to enter an expense.
                print("Categories:", ", ".join(CATEGORIES))  # List choices.
                description = input("Description: ")  # Ask what was bought.
                category = input("Category: ")  # Ask its category.
                amount = input("Amount in dollars: ")  # Read dollars as text.
                expense = tracker.add(  # Validate and save a new expense.
                    description, category, amount  # Supply the typed fields.
                )  # Keep the accepted record for display.
                print("Saved:", format_expense(expense))  # Show accepted data.
            elif choice == "2":  # The user wants to view all records.
                if tracker.expenses == []:  # Check whether the list is empty.
                    print("No expenses yet.")  # Explain the empty result.
                for expense in tracker.expenses:  # Visit every saved record.
                    print(format_expense(expense))  # Show its readable line.
            elif choice == "3":  # The user wants the overall total.
                cents = total_spending(tracker.expenses)  # Add all costs.
                dollars = cents // 100  # Get whole dollars from total cents.
                remainder = cents % 100  # Get leftover cents.
                print(f"Total spending: ${dollars}.{remainder:02d}")  # Show.
            elif choice == "4":  # The user wants one total per category.
                totals = category_totals(tracker.expenses)  # Calculate them.
                for category in CATEGORIES:  # Display categories in set order.
                    cents = totals[category]  # Read this category's total.
                    dollars = cents // 100  # Whole dollars.
                    remainder = cents % 100  # Get its remaining cents.
                    print(f"{category}: ${dollars}.{remainder:02d}")  # Show.
            elif choice == "5":  # The user wants only one category's records.
                category = input("Category to view: ")  # Ask which category.
                matches = filter_by_category(  # Select matching records.
                    tracker.expenses, category  # Supply list and category.
                )  # Finish the function call.
                if matches == []:  # There may be no records in that category.
                    print("No expenses in that category.")  # No matches.
                for expense in matches:  # Visit only matching records.
                    print(format_expense(expense))  # Display each match.
                cents = total_spending(matches)  # Add only matching costs.
                dollars = cents // 100  # Whole matching dollars.
                remainder = cents % 100  # Get its leftover cents.
                print(f"Filtered total: ${dollars}.{remainder:02d}")  # Show.
            else:  # No valid menu option matched the input.
                print("Choose 0, 1, 2, 3, 4, or 5.")  # Ask for a valid choice.
        except (ValueError, OSError, UnicodeError) as error:  # Bad data.
            print("Error:", error)  # Show the problem, then repeat the menu.
        except (EOFError, KeyboardInterrupt):  # End of input or Ctrl+C.
            print("\nSession ended. Accepted expenses are saved.")  # Explain.
            break  # Leave the menu without accepting a partial entry.


if __name__ == "__main__":  # Only start automatically when running this file.
    main()  # Call the main function; importing for tests will not start it.
