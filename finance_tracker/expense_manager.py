"""
expense_manager.py
-------------------
Defines ExpenseManager: manages an in-memory collection of Expense
objects and provides add / remove / search / filter / aggregate
operations used by the rest of the application.
"""

from datetime import datetime
from finance_tracker.expense import Expense, ExpenseValidationError


class ExpenseManager:
    """Manages a collection of Expense objects."""

    def __init__(self):
        self.expenses = []

    # ------------------------------------------------------------------
    # Basic CRUD
    # ------------------------------------------------------------------
    def add_expense(self, amount, category, description="", date=None,
                     recurring=False, frequency=None):
        """Create and add a new expense. Raises ExpenseValidationError on bad input."""
        expense = Expense(amount, category, description, date, recurring, frequency)
        self.expenses.append(expense)
        return expense

    def remove_expense(self, expense_id):
        """Remove an expense by id. Returns True if removed, False if not found."""
        for i, exp in enumerate(self.expenses):
            if exp.id == expense_id:
                del self.expenses[i]
                return True
        return False

    def update_expense(self, expense_id, **fields):
        """Update fields of an existing expense. Returns True if updated."""
        for exp in self.expenses:
            if exp.id == expense_id:
                if "amount" in fields:
                    exp.amount = Expense._validate_amount(fields["amount"])
                if "category" in fields:
                    exp.category = Expense._validate_category(fields["category"])
                if "description" in fields:
                    exp.description = fields["description"]
                if "date" in fields:
                    exp.date = Expense._validate_date(fields["date"])
                return True
        return False

    def get_expense(self, expense_id):
        for exp in self.expenses:
            if exp.id == expense_id:
                return exp
        return None

    # ------------------------------------------------------------------
    # Search & filter
    # ------------------------------------------------------------------
    def search(self, keyword):
        """Search description and category (case-insensitive substring match)."""
        keyword = keyword.lower()
        return [e for e in self.expenses
                if keyword in e.description.lower() or keyword in e.category.lower()]

    def filter_by_category(self, category):
        category = category.strip().title()
        return [e for e in self.expenses if e.category.lower() == category.lower()]

    def filter_by_date_range(self, start_date, end_date):
        """start_date/end_date are 'YYYY-MM-DD' strings, inclusive."""
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        result = []
        for e in self.expenses:
            d = datetime.strptime(e.date, "%Y-%m-%d")
            if start <= d <= end:
                result.append(e)
        return result

    def filter_by_month(self, year, month):
        return [e for e in self.expenses
                if datetime.strptime(e.date, "%Y-%m-%d").year == year
                and datetime.strptime(e.date, "%Y-%m-%d").month == month]

    def filter_by_amount_range(self, min_amount, max_amount):
        return [e for e in self.expenses if min_amount <= e.amount <= max_amount]

    # ------------------------------------------------------------------
    # Aggregates
    # ------------------------------------------------------------------
    def get_total(self, expenses=None):
        expenses = expenses if expenses is not None else self.expenses
        return round(sum(e.amount for e in expenses), 2)

    def get_categories(self):
        return sorted(set(e.category for e in self.expenses))

    def count(self):
        return len(self.expenses)

    def get_recurring(self):
        return [e for e in self.expenses if e.recurring]

    # ------------------------------------------------------------------
    # Bulk load/save helpers (used by file_handler)
    # ------------------------------------------------------------------
    def to_dict_list(self):
        return [e.to_dict() for e in self.expenses]

    def load_from_dict_list(self, dict_list):
        self.expenses = []
        for d in dict_list:
            try:
                self.expenses.append(Expense.from_dict(d))
            except ExpenseValidationError:
                # Skip corrupted records but keep loading the rest
                continue
        return self.expenses

    def clear(self):
        self.expenses = []
