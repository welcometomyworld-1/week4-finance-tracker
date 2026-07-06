"""Unit tests for finance_tracker.expense"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from finance_tracker.expense import Expense, ExpenseValidationError


class TestExpense(unittest.TestCase):

    def test_valid_expense_creation(self):
        e = Expense(amount=100, category="Food", description="Groceries", date="2026-01-15")
        self.assertEqual(e.amount, 100.0)
        self.assertEqual(e.category, "Food")
        self.assertEqual(e.date, "2026-01-15")

    def test_negative_amount_raises(self):
        with self.assertRaises(ExpenseValidationError):
            Expense(amount=-50, category="Food")

    def test_zero_amount_raises(self):
        with self.assertRaises(ExpenseValidationError):
            Expense(amount=0, category="Food")

    def test_non_numeric_amount_raises(self):
        with self.assertRaises(ExpenseValidationError):
            Expense(amount="abc", category="Food")

    def test_empty_category_raises(self):
        with self.assertRaises(ExpenseValidationError):
            Expense(amount=10, category="")

    def test_invalid_date_format_raises(self):
        with self.assertRaises(ExpenseValidationError):
            Expense(amount=10, category="Food", date="15-01-2026")

    def test_default_date_is_today(self):
        from datetime import datetime
        e = Expense(amount=10, category="Food")
        self.assertEqual(e.date, datetime.now().strftime("%Y-%m-%d"))

    def test_to_dict_and_from_dict_roundtrip(self):
        e = Expense(amount=250.5, category="Bills", description="Electricity", date="2026-02-01")
        data = e.to_dict()
        e2 = Expense.from_dict(data)
        self.assertEqual(e.amount, e2.amount)
        self.assertEqual(e.category, e2.category)
        self.assertEqual(e.date, e2.date)
        self.assertEqual(e.description, e2.description)

    def test_recurring_expense_has_frequency(self):
        e = Expense(amount=999, category="Bills", description="Rent",
                     recurring=True, frequency="monthly")
        self.assertTrue(e.recurring)
        self.assertEqual(e.frequency, "monthly")

    def test_non_recurring_expense_has_no_frequency(self):
        e = Expense(amount=50, category="Food", recurring=False)
        self.assertIsNone(e.frequency)


if __name__ == "__main__":
    unittest.main()
