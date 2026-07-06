"""
expense.py
----------
Defines the Expense class: the core data structure of the Personal
Finance Tracker. Each Expense represents a single spending record with
a date, amount, category, description, and optional recurring info.
"""

from datetime import datetime
import itertools

# Allowed categories for validation. Feel free to extend this list.
VALID_CATEGORIES = [
    "Food", "Transport", "Entertainment", "Bills",
    "Shopping", "Health", "Education", "Other"
]

DATE_FORMAT = "%Y-%m-%d"


class ExpenseValidationError(Exception):
    """Raised when expense data fails validation."""
    pass


class Expense:
    """Represents a single expense record."""

    _id_counter = itertools.count(1)

    def __init__(self, amount, category, description="", date=None,
                 recurring=False, frequency=None, expense_id=None):
        self.id = expense_id if expense_id is not None else next(Expense._id_counter)
        self.amount = self._validate_amount(amount)
        self.category = self._validate_category(category)
        self.description = description.strip() if description else ""
        self.date = self._validate_date(date)
        self.recurring = bool(recurring)
        self.frequency = frequency if recurring else None

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _validate_amount(amount):
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ExpenseValidationError(f"Invalid amount: {amount!r}. Must be a number.")
        if amount <= 0:
            raise ExpenseValidationError("Amount must be greater than zero.")
        return round(amount, 2)

    @staticmethod
    def _validate_category(category):
        if not category or not isinstance(category, str):
            raise ExpenseValidationError("Category must be a non-empty string.")
        category = category.strip().title()
        if category not in VALID_CATEGORIES:
            # Allow custom categories but warn via exception message is too strict;
            # instead we accept it but normalize casing.
            return category
        return category

    @staticmethod
    def _validate_date(date):
        if date is None:
            return datetime.now().strftime(DATE_FORMAT)
        if isinstance(date, datetime):
            return date.strftime(DATE_FORMAT)
        if isinstance(date, str):
            try:
                datetime.strptime(date, DATE_FORMAT)
                return date
            except ValueError:
                raise ExpenseValidationError(
                    f"Invalid date format: {date!r}. Expected YYYY-MM-DD."
                )
        raise ExpenseValidationError("Date must be a string 'YYYY-MM-DD' or a datetime object.")

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------
    def to_dict(self):
        return {
            "id": self.id,
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "date": self.date,
            "recurring": self.recurring,
            "frequency": self.frequency,
        }

    @classmethod
    def from_dict(cls, data):
        expense = cls(
            amount=data["amount"],
            category=data["category"],
            description=data.get("description", ""),
            date=data.get("date"),
            recurring=data.get("recurring", False),
            frequency=data.get("frequency"),
            expense_id=data.get("id"),
        )
        return expense

    def __repr__(self):
        return (f"Expense(id={self.id}, date={self.date}, amount={self.amount}, "
                f"category={self.category!r}, description={self.description!r})")

    def __str__(self):
        tag = " [recurring]" if self.recurring else ""
        return f"#{self.id:<4} {self.date}  {self.category:<14} ₹{self.amount:>10.2f}  {self.description}{tag}"
