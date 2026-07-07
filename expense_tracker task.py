"""
Personal Expense Tracker CLI Application
=========================================

A command-line application to track daily expenses, categorize them,
and view summaries. Data is persisted to a CSV file.

Concepts practiced:
- Variables, data types, operators
- Control flow (if-else, for, while)
- Functions and modular code
- File handling (CSV read/write)
- Data structures (lists, dictionaries)
- User input handling and exception handling
"""

import csv
import os
from datetime import datetime

# ---------------------------------------------------------------------------
# Configuration / Global Data
# ---------------------------------------------------------------------------

DATA_FILE = "expenses.csv"
FIELDNAMES = ["ID", "Date", "Category", "Description", "Amount", "Payment_Mode"]

DEFAULT_CATEGORIES = [
    "Food", "Transport", "Entertainment", "Shopping", "Bills",
    "Education", "Healthcare", "Travel", "Rent", "Others"
]

DATE_FORMAT = "%Y-%m-%d"


# ---------------------------------------------------------------------------
# File Handling
# ---------------------------------------------------------------------------

def load_expenses(filename=DATA_FILE):
    """
    Load expenses from a CSV file into a list of dictionaries.
    If the file doesn't have an ID column (raw/legacy export), IDs are
    generated automatically. Returns an empty list if the file is missing.
    """
    expenses = []

    if not os.path.exists(filename):
        return expenses

    with open(filename, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        next_id = 1
        for row in reader:
            # Handle files that don't already have an ID column
            if "ID" not in row or not row.get("ID"):
                row["ID"] = str(next_id)

            try:
                row["Amount"] = float(row["Amount"])
            except (ValueError, TypeError):
                row["Amount"] = 0.0

            expenses.append(row)
            next_id += 1

    return expenses


def save_expenses(expenses, filename=DATA_FILE):
    """Write the list of expense dictionaries back to the CSV file."""
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for exp in expenses:
            writer.writerow({
                "ID": exp["ID"],
                "Date": exp["Date"],
                "Category": exp["Category"],
                "Description": exp["Description"],
                "Amount": exp["Amount"],
                "Payment_Mode": exp.get("Payment_Mode", "N/A"),
            })
    print(f"\n[Saved] {len(expenses)} expense(s) written to '{filename}'.")


# ---------------------------------------------------------------------------
# Input Validation Helpers
# ---------------------------------------------------------------------------

def get_valid_date(prompt="Enter date (YYYY-MM-DD): "):
    """Keep asking until the user enters a valid date string."""
    while True:
        date_str = input(prompt).strip()
        try:
            datetime.strptime(date_str, DATE_FORMAT)
            return date_str
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g. 2026-01-15).")


def get_valid_amount(prompt="Enter amount: "):
    """Keep asking until the user enters a positive number."""
    while True:
        amount_str = input(prompt).strip()
        try:
            amount = float(amount_str)
            if amount <= 0:
                print("Amount must be greater than zero.")
                continue
            return amount
        except ValueError:
            print("Invalid amount. Please enter a numeric value (e.g. 250 or 99.50).")


def get_valid_category(categories):
    """Let the user pick an existing category or type a new one."""
    print("\nAvailable categories:")
    for i, cat in enumerate(categories, start=1):
        print(f"  {i}. {cat}")
    print(f"  {len(categories) + 1}. Add a new category")

    while True:
        choice = input("Choose a category number: ").strip()
        if not choice.isdigit():
            print("Please enter a valid number.")
            continue

        choice = int(choice)
        if 1 <= choice <= len(categories):
            return categories[choice - 1]
        elif choice == len(categories) + 1:
            new_cat = input("Enter new category name: ").strip().title()
            if new_cat and new_cat not in categories:
                categories.append(new_cat)
                print(f"Category '{new_cat}' added.")
            return new_cat if new_cat else "Others"
        else:
            print("Invalid choice. Try again.")


def get_next_id(expenses):
    """Generate the next numeric ID based on existing expenses."""
    if not expenses:
        return "1"
    existing_ids = [int(e["ID"]) for e in expenses if str(e["ID"]).isdigit()]
    return str(max(existing_ids) + 1) if existing_ids else "1"


# ---------------------------------------------------------------------------
# Core Features
# ---------------------------------------------------------------------------

def add_expense(expenses, categories):
    """Prompt the user for details and append a new expense."""
    print("\n--- Add New Expense ---")
    date_str = get_valid_date()
    category = get_valid_category(categories)
    description = input("Enter description: ").strip() or "N/A"
    amount = get_valid_amount()
    payment_mode = input("Enter payment mode (Cash/UPI/Credit Card/etc.): ").strip() or "N/A"

    new_expense = {
        "ID": get_next_id(expenses),
        "Date": date_str,
        "Category": category,
        "Description": description,
        "Amount": amount,
        "Payment_Mode": payment_mode,
    }
    expenses.append(new_expense)
    print(f"\nExpense added successfully! (ID: {new_expense['ID']})")


def print_expense_table(expense_list):
    """Nicely print a list of expense dictionaries as a table."""
    if not expense_list:
        print("No expenses to display.")
        return

    header = f"{'ID':<5}{'Date':<12}{'Category':<15}{'Description':<20}{'Amount':<10}{'Payment Mode':<15}"
    print(header)
    print("-" * len(header))

    total = 0.0
    for exp in expense_list:
        print(
            f"{exp['ID']:<5}{exp['Date']:<12}{exp['Category']:<15}"
            f"{exp['Description'][:18]:<20}{exp['Amount']:<10.2f}{exp['Payment_Mode']:<15}"
        )
        total += exp["Amount"]

    print("-" * len(header))
    print(f"{'Total':<62}{total:.2f}")


def view_all_expenses(expenses):
    print("\n--- All Expenses ---")
    print_expense_table(expenses)


def view_expenses_by_range(expenses):
    print("\n--- View Expenses by Date Range ---")
    start_str = get_valid_date("Enter start date (YYYY-MM-DD): ")
    end_str = get_valid_date("Enter end date (YYYY-MM-DD): ")

    start_date = datetime.strptime(start_str, DATE_FORMAT)
    end_date = datetime.strptime(end_str, DATE_FORMAT)

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    filtered = [
        exp for exp in expenses
        if start_date <= datetime.strptime(exp["Date"], DATE_FORMAT) <= end_date
    ]

    print(f"\nExpenses from {start_date.date()} to {end_date.date()}:")
    print_expense_table(filtered)


def find_expense_by_id(expenses, expense_id):
    for exp in expenses:
        if exp["ID"] == expense_id:
            return exp
    return None


def edit_expense(expenses, categories):
    print("\n--- Edit Expense ---")
    view_all_expenses(expenses)
    expense_id = input("\nEnter the ID of the expense to edit: ").strip()
    expense = find_expense_by_id(expenses, expense_id)

    if not expense:
        print(f"No expense found with ID {expense_id}.")
        return

    print("Leave a field blank to keep its current value.")

    new_date = input(f"Date [{expense['Date']}]: ").strip()
    if new_date:
        try:
            datetime.strptime(new_date, DATE_FORMAT)
            expense["Date"] = new_date
        except ValueError:
            print("Invalid date format, keeping original value.")

    print(f"Current category: {expense['Category']}")
    if input("Change category? (y/n): ").strip().lower() == "y":
        expense["Category"] = get_valid_category(categories)

    new_desc = input(f"Description [{expense['Description']}]: ").strip()
    if new_desc:
        expense["Description"] = new_desc

    new_amount = input(f"Amount [{expense['Amount']}]: ").strip()
    if new_amount:
        try:
            amount_val = float(new_amount)
            if amount_val > 0:
                expense["Amount"] = amount_val
            else:
                print("Amount must be positive, keeping original value.")
        except ValueError:
            print("Invalid amount, keeping original value.")

    new_mode = input(f"Payment Mode [{expense['Payment_Mode']}]: ").strip()
    if new_mode:
        expense["Payment_Mode"] = new_mode

    print("Expense updated successfully!")


def delete_expense(expenses):
    print("\n--- Delete Expense ---")
    view_all_expenses(expenses)
    expense_id = input("\nEnter the ID of the expense to delete: ").strip()
    expense = find_expense_by_id(expenses, expense_id)

    if not expense:
        print(f"No expense found with ID {expense_id}.")
        return

    confirm = input(
        f"Are you sure you want to delete '{expense['Description']}' "
        f"({expense['Amount']:.2f})? (y/n): "
    ).strip().lower()

    if confirm == "y":
        expenses.remove(expense)
        print("Expense deleted successfully.")
    else:
        print("Deletion cancelled.")


def manage_categories(categories):
    while True:
        print("\n--- Manage Categories ---")
        for i, cat in enumerate(categories, start=1):
            print(f"  {i}. {cat}")
        print("\n1. Add category")
        print("2. Remove category")
        print("3. Back to main menu")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            new_cat = input("Enter new category name: ").strip().title()
            if not new_cat:
                print("Category name cannot be empty.")
            elif new_cat in categories:
                print("Category already exists.")
            else:
                categories.append(new_cat)
                print(f"Category '{new_cat}' added.")
        elif choice == "2":
            name = input("Enter category name to remove: ").strip().title()
            if name in categories:
                categories.remove(name)
                print(f"Category '{name}' removed.")
            else:
                print("Category not found.")
        elif choice == "3":
            break
        else:
            print("Invalid option, please try again.")


# ---------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------

def monthly_summary(expenses):
    print("\n--- Monthly Summary ---")
    month_str = input("Enter month to summarize (YYYY-MM): ").strip()

    try:
        target = datetime.strptime(month_str, "%Y-%m")
    except ValueError:
        print("Invalid month format. Please use YYYY-MM (e.g. 2026-01).")
        return

    matches = [
        exp for exp in expenses
        if datetime.strptime(exp["Date"], DATE_FORMAT).year == target.year
        and datetime.strptime(exp["Date"], DATE_FORMAT).month == target.month
    ]

    if not matches:
        print(f"No expenses found for {month_str}.")
        return

    by_category = {}
    total = 0.0
    for exp in matches:
        by_category[exp["Category"]] = by_category.get(exp["Category"], 0.0) + exp["Amount"]
        total += exp["Amount"]

    print(f"\nSummary for {month_str}:")
    print(f"{'Category':<20}{'Amount':<10}")
    print("-" * 30)
    for cat, amt in sorted(by_category.items(), key=lambda x: x[1], reverse=True):
        print(f"{cat:<20}{amt:<10.2f}")
    print("-" * 30)
    print(f"{'Total':<20}{total:<10.2f}")
    print(f"Number of transactions: {len(matches)}")


def weekly_summary(expenses):
    print("\n--- Weekly Summary ---")
    ref_date_str = get_valid_date("Enter any date within the week (YYYY-MM-DD): ")
    ref_date = datetime.strptime(ref_date_str, DATE_FORMAT)

    # Determine the Monday-to-Sunday week containing the reference date
    week_start = ref_date.replace(
        day=ref_date.day
    )
    weekday = ref_date.weekday()  # Monday = 0
    week_start = ref_date.fromordinal(ref_date.toordinal() - weekday)
    week_end = week_start.fromordinal(week_start.toordinal() + 6)

    matches = [
        exp for exp in expenses
        if week_start <= datetime.strptime(exp["Date"], DATE_FORMAT) <= week_end
    ]

    print(f"\nWeek: {week_start.date()} to {week_end.date()}")
    if not matches:
        print("No expenses found for this week.")
        return

    by_category = {}
    total = 0.0
    for exp in matches:
        by_category[exp["Category"]] = by_category.get(exp["Category"], 0.0) + exp["Amount"]
        total += exp["Amount"]

    print(f"{'Category':<20}{'Amount':<10}")
    print("-" * 30)
    for cat, amt in sorted(by_category.items(), key=lambda x: x[1], reverse=True):
        print(f"{cat:<20}{amt:<10.2f}")
    print("-" * 30)
    print(f"{'Total':<20}{total:<10.2f}")
    print(f"Number of transactions: {len(matches)}")


# ---------------------------------------------------------------------------
# Main Menu / Program Loop
# ---------------------------------------------------------------------------

def build_category_list(expenses):
    """Seed the working category list with defaults plus anything found in data."""
    categories = list(DEFAULT_CATEGORIES)
    for exp in expenses:
        cat = exp.get("Category", "").strip().title()
        if cat and cat not in categories:
            categories.append(cat)
    return categories


def print_menu():
    print("\n" + "=" * 40)
    print("     PERSONAL EXPENSE TRACKER")
    print("=" * 40)
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. View Expenses by Date Range")
    print("4. Edit Expense")
    print("5. Delete Expense")
    print("6. Manage Categories")
    print("7. Monthly Summary")
    print("8. Weekly Summary")
    print("9. Save")
    print("0. Save & Exit")
    print("=" * 40)


def main():
    print("Welcome to the Personal Expense Tracker!")
    expenses = load_expenses()
    categories = build_category_list(expenses)
    print(f"Loaded {len(expenses)} expense(s) from '{DATA_FILE}'.")

    while True:
        print_menu()
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                add_expense(expenses, categories)
            elif choice == "2":
                view_all_expenses(expenses)
            elif choice == "3":
                view_expenses_by_range(expenses)
            elif choice == "4":
                edit_expense(expenses, categories)
            elif choice == "5":
                delete_expense(expenses)
            elif choice == "6":
                manage_categories(categories)
            elif choice == "7":
                monthly_summary(expenses)
            elif choice == "8":
                weekly_summary(expenses)
            elif choice == "9":
                save_expenses(expenses)
            elif choice == "0":
                save_expenses(expenses)
                print("Goodbye! Your expenses have been saved.")
                break
            else:
                print("Invalid option. Please choose a number from the menu.")
        except Exception as e:
            # Catch-all so an unexpected error never crashes the whole app
            print(f"\n[Error] Something went wrong: {e}")
            print("Please try again.")


if __name__ == "__main__":
    main()
