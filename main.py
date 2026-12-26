import argparse
import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation

from expense import Expense
from storage import ExpenseStorage


def print_expenses(expenses):
    if not expenses:
        print("No expenses found.")
        return

    print(f"{'ID':<5} {'Date':<12} {'Category':<18} "
          f"{'Amount':>10}  Description")
    print("-" * 75)

    for expense in expenses:
        print(
            f"{expense.id:<5} "
            f"{expense.date.isoformat():<12} "
            f"{expense.category:<18} "
            f"${expense.amount:>9.2f}  "
            f"{expense.description}"
        )


def print_summary(summary):
    if not summary:
        print("No expenses found.")
        return

    total = sum(summary.values())

    for category, amount in summary.items():
        percentage = amount / total * 100
        print(f"{category:<20} ${amount:>10.2f} "
              f"({percentage:.1f}%)")

    print("-" * 45)
    print(f"{'Total':<20} ${total:>10.2f}")


def main():
    parser = argparse.ArgumentParser(
        description="Personal Expense Tracker"
    )

    parser.add_argument("--db", default="expenses.db")

    commands = parser.add_subparsers(
        dest="command", required=True
    )

    add = commands.add_parser("add")
    add.add_argument("description")
    add.add_argument("amount", type=Decimal)
    add.add_argument("category")
    add.add_argument("--date", type=date.fromisoformat,
                     default=date.today())

    listing = commands.add_parser("list")
    listing.add_argument("--category")
    listing.add_argument("--start", type=date.fromisoformat)
    listing.add_argument("--end", type=date.fromisoformat)

    update = commands.add_parser("update")
    update.add_argument("id", type=int)
    update.add_argument("--description")
    update.add_argument("--amount", type=Decimal)
    update.add_argument("--category")
    update.add_argument("--date", type=date.fromisoformat)

    delete = commands.add_parser("delete")
    delete.add_argument("id", type=int)

    commands.add_parser("summary")

    monthly = commands.add_parser("monthly")
    monthly.add_argument("year", type=int)
    monthly.add_argument("month", type=int)

    args = parser.parse_args()

    try:
        storage = ExpenseStorage(args.db)

        if args.command == "add":
            expense = Expense(
                description=args.description,
                amount=args.amount,
                category=args.category,
                date=args.date
            )
            storage.add_expense(expense)
            print(f"Expense added successfully. ID: {expense.id}")

        elif args.command == "list":
            if args.start and args.end and args.start > args.end:
                raise ValueError("Start date cannot exceed end date")

            print_expenses(storage.filter_expenses(
                category=args.category,
                start_date=args.start,
                end_date=args.end
            ))

        elif args.command == "update":
            existing = storage.get_expense(args.id)

            if existing is None:
                raise ValueError("Expense not found")

            expense = Expense(
                id=existing.id,
                description=args.description
                    if args.description is not None
                    else existing.description,
                amount=args.amount
                    if args.amount is not None
                    else existing.amount,
                category=args.category
                    if args.category is not None
                    else existing.category,
                date=args.date
                    if args.date is not None
                    else existing.date
            )

            if not storage.update_expense(expense):
                raise ValueError("Expense not found")

            print("Expense updated successfully.")

        elif args.command == "delete":
            if not storage.delete_expense(args.id):
                raise ValueError("Expense not found")

            print("Expense deleted successfully.")

        elif args.command == "summary":
            print("All-time spending summary")
            print_summary(storage.spending_by_category())

        elif args.command == "monthly":
            print(f"Spending summary: {args.year}-{args.month:02d}")
            print_summary(
                storage.monthly_summary(args.year, args.month)
            )

    except (ValueError, InvalidOperation, sqlite3.Error,
            OverflowError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
