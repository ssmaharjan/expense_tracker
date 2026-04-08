import argparse          # handles command-line argument parsing
import json              # reads and writes JSON data
from pathlib import Path # provides an easy way to work with file paths
from datetime import date # gets today's date

# path to the JSON file where all expenses are stored
DATA_FILE = Path("expenses.json")


def load_expenses():
    """Read expenses from the JSON file. Returns an empty list if the file doesn't exist yet."""
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text())
        except json.JSONDecodeError:
            print("Error: expenses.json is corrupted. Starting with empty list.")
            return []
    return []

def save_expenses(expenses):
    """Write the full list of expenses back to the JSON file."""
    DATA_FILE.write_text(json.dumps(expenses, indent=2))


def add_expense(amount, category, note=""):
    """Create a new expense entry and save it to the file."""
    # reject invalid amounts before anything gets saved
    if amount <= 0:
        print("Error: amount must be greater than zero.")
        return
    expenses = load_expenses()
    entry = {
        # use the highest existing ID + 1 so IDs stay unique even after deletions
        "id": max((exp['id'] for exp in expenses), default=0) + 1,
        "date": str(date.today()),
        "amount": amount,
        "category": category,
        "note": note, 
    }
    expenses.append(entry)   # add the new entry to the list
    save_expenses(expenses)  # write the updated list to disk
    print(f"Added: ${amount:.2f} in {category}")

def list_expenses(category, month):
    """Display expenses, optionally filtered by category and/or month."""
    expenses = load_expenses()
    count = 0  # tracks how many expenses matched the filters
    if not expenses:
        print("No expenses recorded.")
        return
    for exp in expenses:
        # skip entries that don't match the category filter (if one was given)
        if category and exp['category'] != category:
            continue
        # skip entries whose date doesn't start with the month string (e.g. "2026-04")
        if month and not exp['date'].startswith(month):
            continue
        print(f"{exp['id']}. {exp['date']} - ${exp['amount']:.2f} in {exp['category']} - {exp['note']}")
        count += 1

    if count == 0:
        print("nothing was recorded. Check format")

def summary_expenses():
    """Show total spending broken down by category."""
    expenses = load_expenses()
    totals = {}  # dictionary to accumulate spending per category
    if not expenses:
        print("No expenses recorded.")
        return
    # add each expense's amount to its category's running total
    for exp in expenses:
        totals[exp['category']] = totals.get(exp['category'], 0) + exp['amount']
    # print each category and its total, then the grand total
    total = 0
    for cat, amount in totals.items():
        print(f"{cat}: ${amount:.2f}")
        total += amount
    print("-------------------")
    print(f"Total: ${total:.2f}")

def delete_expenses(expense_id):
    """Remove an expense by its ID."""
    expenses = load_expenses()
    before = len(expenses)
    # rebuild the list without the matching expense
    expenses = [exp for exp in expenses if exp['id'] != expense_id]
    # if the length didn't change, nothing was deleted
    if len(expenses) == before:
        print(f"No expense found with id #{expense_id}")
        return
    save_expenses(expenses)
    print(f"Deleted expense #{expense_id}")

    
# only runs when you execute this file directly (not when imported as a module)
if __name__ == "__main__":
    # set up the argument parser with subcommands: add, list, summary, delete
    parser = argparse.ArgumentParser(description="Expense Tracker")
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add")
    list_parser = subparsers.add_parser("list")
    summary_parser = subparsers.add_parser("summary")
    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("--id", type=int, required=True)
    list_parser.add_argument("--category", type=str, default="")
    list_parser.add_argument("--month", type=str, default="")
    add_parser.add_argument("--amount", type=float, required=True)
    add_parser.add_argument("--category", type=str, required=True)
    add_parser.add_argument("--note", type=str, default="")


    args = parser.parse_args()  # parse the command-line input

    # route to the correct function based on which subcommand was used
    if args.command == "add":
        add_expense(args.amount, args.category, args.note)
    elif args.command == "list":
        list_expenses(args.category, args.month)
    elif args.command == "summary":
        summary_expenses()
    elif args.command == "delete":
        delete_expenses(args.id)
    else:
        parser.print_help()

