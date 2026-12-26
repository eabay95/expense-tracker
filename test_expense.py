import unittest
from datetime import date
from decimal import Decimal

from expense import Expense


class TestExpense(unittest.TestCase):

    def make_expense(self, **kwargs):
        values = {
            "description": "Groceries",
            "amount": Decimal("45.99"),
            "category": "Food",
            "date": date(2026, 12, 25)
        }
        values.update(kwargs)
        return Expense(**values)

    def test_create_expense(self):
        expense = self.make_expense()
        self.assertEqual(expense.description, "Groceries")
        self.assertEqual(expense.amount, Decimal("45.99"))
        self.assertEqual(expense.category, "Food")

    def test_default_id(self):
        self.assertIsNone(self.make_expense().id)

    def test_decimal_conversion(self):
        expense = self.make_expense(amount="12.50")
        self.assertEqual(expense.amount, Decimal("12.50"))

    def test_empty_description(self):
        with self.assertRaises(ValueError):
            self.make_expense(description="")

    def test_empty_category(self):
        with self.assertRaises(ValueError):
            self.make_expense(category=" ")

    def test_negative_amount(self):
        with self.assertRaises(ValueError):
            self.make_expense(amount="-10.00")

    def test_zero_amount(self):
        with self.assertRaises(ValueError):
            self.make_expense(amount="0")

    def test_non_finite_amount(self):
        for amount in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(amount=amount):
                with self.assertRaises(ValueError):
                    self.make_expense(amount=amount)

    def test_whitespace_normalization(self):
        expense = self.make_expense(
            description=" Groceries ",
            category=" Food "
        )
        self.assertEqual(expense.description, "Groceries")
        self.assertEqual(expense.category, "Food")


if __name__ == "__main__":
    unittest.main()
