import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal

from expense import Expense


class ExpenseStorage:
    def __init__(self, db_path="expenses.db"):
        self.db_path = db_path
        self.initialize_database()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self):
        with closing(self.connect()) as conn, conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    amount_cents INTEGER NOT NULL
                        CHECK (amount_cents > 0),
                    category TEXT NOT NULL,
                    date TEXT NOT NULL
                )
            """)

    @staticmethod
    def to_cents(amount):
        cents = amount * 100
        if cents != cents.to_integral_value():
            raise ValueError("Amount cannot exceed two decimal places")
        return int(cents)

    @staticmethod
    def row_to_expense(row):
        return Expense(
            id=row["id"],
            description=row["description"],
            amount=Decimal(row["amount_cents"]) / 100,
            category=row["category"],
            date=date.fromisoformat(row["date"])
        )

    def add_expense(self, expense):
        with closing(self.connect()) as conn, conn:
            cursor = conn.execute("""
                INSERT INTO expenses
                (description, amount_cents, category, date)
                VALUES (?, ?, ?, ?)
            """, (
                expense.description,
                self.to_cents(expense.amount),
                expense.category,
                expense.date.isoformat()
            ))

            expense_id = cursor.lastrowid

        expense.id = expense_id
        return expense

    def get_expenses(self):
        with closing(self.connect()) as conn:
            rows = conn.execute("""
                SELECT * FROM expenses
                ORDER BY date DESC, id DESC
            """).fetchall()

        return [self.row_to_expense(row) for row in rows]

    def get_expense(self, expense_id):
        with closing(self.connect()) as conn:
            row = conn.execute("""
                SELECT * FROM expenses WHERE id = ?
            """, (expense_id,)).fetchone()

        return self.row_to_expense(row) if row else None

    def update_expense(self, expense):
        with closing(self.connect()) as conn, conn:
            cursor = conn.execute("""
                UPDATE expenses
                SET description = ?,
                    amount_cents = ?,
                    category = ?,
                    date = ?
                WHERE id = ?
            """, (
                expense.description,
                self.to_cents(expense.amount),
                expense.category,
                expense.date.isoformat(),
                expense.id
            ))

            return cursor.rowcount > 0

    def delete_expense(self, expense_id):
        with closing(self.connect()) as conn, conn:
            cursor = conn.execute("""
                DELETE FROM expenses WHERE id = ?
            """, (expense_id,))

            return cursor.rowcount > 0

    def filter_expenses(self, category=None,
                        start_date=None, end_date=None):
        query = "SELECT * FROM expenses WHERE 1=1"
        params = []

        if category:
            query += " AND category = ? COLLATE NOCASE"
            params.append(category)

        if start_date:
            query += " AND date >= ?"
            params.append(start_date.isoformat())

        if end_date:
            query += " AND date <= ?"
            params.append(end_date.isoformat())

        query += " ORDER BY date DESC, id DESC"

        with closing(self.connect()) as conn:
            rows = conn.execute(query, params).fetchall()

        return [self.row_to_expense(row) for row in rows]

    def total_spending(self):
        with closing(self.connect()) as conn:
            row = conn.execute("""
                SELECT COALESCE(SUM(amount_cents), 0) AS total
                FROM expenses
            """).fetchone()

        return Decimal(row["total"]) / 100

    def spending_by_category(self):
        with closing(self.connect()) as conn:
            rows = conn.execute("""
                SELECT category, SUM(amount_cents) AS total
                FROM expenses
                GROUP BY category COLLATE NOCASE
                ORDER BY total DESC
            """).fetchall()

        return {
            row["category"]: Decimal(row["total"]) / 100
            for row in rows
        }

    def monthly_summary(self, year, month):
        if not 1 <= month <= 12:
            raise ValueError("Month must be between 1 and 12")

        period = f"{year:04d}-{month:02d}"

        with closing(self.connect()) as conn:
            rows = conn.execute("""
                SELECT category, SUM(amount_cents) AS total
                FROM expenses
                WHERE strftime('%Y-%m', date) = ?
                GROUP BY category COLLATE NOCASE
                ORDER BY total DESC
            """, (period,)).fetchall()

        return {
            row["category"]: Decimal(row["total"]) / 100
            for row in rows
        }
