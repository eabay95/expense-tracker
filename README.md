# Personal Expense Tracker

A Python command-line application for tracking personal
expenses and analyzing spending using SQLite.

## Features

- Create, read, update, and delete expenses
- Persistent SQLite storage
- Category and date-range filtering
- All-time and monthly spending summaries
- Accurate monetary calculations using Decimal and integer cents
- Parameterized SQL queries
- 27 automated unit tests

## Technologies

- Python 3.10+
- SQLite
- argparse
- dataclasses
- unittest

No third-party dependencies are required.

## Getting Started

```bash
git clone https://github.com/eabay95/expense-tracker.git
cd expense-tracker
python3 main.py --help
```

## Usage

### Add an expense

```bash
python3 main.py add "Groceries" 45.99 Food
```

### List expenses

```bash
python3 main.py list
```

### Filter expenses

```bash
python3 main.py list --category Food
python3 main.py list --start 2026-12-01 --end 2026-12-31
```

### Update an expense

```bash
python3 main.py update 1 --amount 55.99
```

### Delete an expense

```bash
python3 main.py delete 1
```

### Generate spending reports

```bash
python3 main.py summary
python3 main.py monthly 2026 12
```

## Architecture

- `main.py`: Command-line interface
- `expense.py`: Expense model and validation
- `storage.py`: Database operations and reporting
- `test_expense.py`: Expense model tests
- `test_storage.py`: Database and reporting tests

## Testing

```bash
python3 -m unittest -v
```

## Privacy

Expense records are stored locally in SQLite.
Database files are excluded from version control.
The database is not encrypted by the application.

## Author

Elias Abay

Part of a 100-project software engineering learning roadmap.
