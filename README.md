# Expense Tracker

A simple command-line expense tracker built with Python. Add, list, summarize, and delete expenses stored locally in JSON.

## Usage

```bash
# Add an expense
python tracker.py add --amount 12.50 --category food --note "lunch burrito"
python tracker.py add --amount 55.00 --category transport --note "gas fill-up"
python tracker.py add --amount 9.99 --category entertainment --note "Netflix subscription"
python tracker.py add --amount 120.00 --category utilities --note "electric bill"
python tracker.py add --amount 4.75 --category food --note "morning coffee"

# List all expenses
python tracker.py list

# List by category
python tracker.py list --category food

# List by month (YYYY-MM format)
python tracker.py list --month 2026-04

# View spending summary by category
python tracker.py summary

# Delete an expense by ID
python tracker.py delete --id 1
```

## Requirements

- Python 3.6+
- No external dependencies

## Running Tests

```bash
python3 -m unittest test_tracker.py -v
```
