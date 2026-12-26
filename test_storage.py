import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from expense import Expense
from storage import ExpenseStorage


class TestExpenseStorage(unittest.TestCase):

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.db_path = Path(self.directory.name) / "test.db"
        self.storage = ExpenseStorage(self.db_path)

    def add_expense(self, description="Groceries",
                    amount="45.99", category="Food",
                    expense_date=None):
        return self.storage.add_expense(Expense(
            description=description,
            amount=Decimal(amount),
            category=category,
            date=expense_date or date(2026, 12, 25)
        ))

    def test_database_initialization(self):
        self.assertTrue(self.db_path.exists())

    def test_add_expense(self):
        expense = self.add_expense()
        self.assertIsNotNone(expense.id)

    def test_get_expense(self):
        expense = self.add_expense()
        self.assertEqual(
            self.storage.get_expense(expense.id), expense
        )

    def test_get_nonexistent_expense(self):
        self.assertIsNone(self.storage.get_expense(999))

    def test_list_expenses(self):
        self.add_expense()
        self.add_expense("Gas", "50", "Transportation")
        self.assertEqual(len(self.storage.get_expenses()), 2)

    def test_update_expense(self):
        expense = self.add_expense()
        expense.amount = Decimal("55.99")
        self.assertTrue(self.storage.update_expense(expense))
        self.assertEqual(
            self.storage.get_expense(expense.id).amount,
            Decimal("55.99")
        )

    def test_delete_expense(self):
        expense = self.add_expense()
        self.assertTrue(self.storage.delete_expense(expense.id))
        self.assertIsNone(self.storage.get_expense(expense.id))

    def test_delete_nonexistent_expense(self):
        self.assertFalse(self.storage.delete_expense(999))

    def test_category_filter(self):
        self.add_expense()
        self.add_expense("Gas", "50", "Transportation")
        results = self.storage.filter_expenses(category="food")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].category, "Food")

    def test_date_filter(self):
        self.add_expense()
        self.add_expense(
            expense_date=date(2026, 11, 25)
        )
        results = self.storage.filter_expenses(
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 31)
        )
        self.assertEqual(len(results), 1)

    def test_total_spending(self):
        self.add_expense(amount="0.10")
        self.add_expense(amount="0.20")
        self.assertEqual(
            self.storage.total_spending(), Decimal("0.30")
        )

    def test_empty_total(self):
        self.assertEqual(
            self.storage.total_spending(), Decimal("0")
        )

    def test_category_summary(self):
        self.add_expense(amount="10")
        self.add_expense(amount="20")
        self.add_expense("Gas", "50", "Transportation")
        self.assertEqual(
            self.storage.spending_by_category(),
            {
                "Food": Decimal("30"),
                "Transportation": Decimal("50")
            }
        )

    def test_monthly_summary(self):
        self.add_expense(amount="20")
        self.add_expense(
            amount="50",
            expense_date=date(2026, 11, 25)
        )
        self.assertEqual(
            self.storage.monthly_summary(2026, 12),
            {"Food": Decimal("20")}
        )

    def test_invalid_month(self):
        with self.assertRaises(ValueError):
            self.storage.monthly_summary(2026, 13)

    def test_persistence(self):
        expense = self.add_expense()
        reopened = ExpenseStorage(self.db_path)
        self.assertEqual(
            reopened.get_expense(expense.id), expense
        )

    def test_excess_decimal_precision(self):
        with self.assertRaises(ValueError):
            self.add_expense(amount="10.999")

    def test_sql_injection_safety(self):
        description = "'; DROP TABLE expenses; --"
        expense = self.add_expense(description=description)
        self.assertEqual(
            self.storage.get_expense(expense.id).description,
            description
        )


if __name__ == "__main__":
    unittest.main()
