"""
utils.py
--------
Small reusable helpers: input validation, currency formatting,
budget tracking, and a simple expense prediction model.
"""

from datetime import datetime
from collections import defaultdict


def parse_float(text):
    """Safely parse a float from user input. Returns None if invalid."""
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def valid_date_string(text):
    """Return True if text is a valid YYYY-MM-DD date."""
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except (TypeError, ValueError):
        return False


def format_currency(amount):
    return f"₹{amount:,.2f}"


def prompt_nonempty(prompt_text):
    """Repeatedly prompt until the user enters a non-empty string."""
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


class Budget:
    """Tracks a monthly budget, optionally per category."""

    def __init__(self):
        # {"overall": 5000.0, "Food": 1500.0, ...}
        self.limits = {}

    def set_limit(self, amount, category="overall"):
        if amount <= 0:
            raise ValueError("Budget limit must be greater than zero.")
        self.limits[category] = round(float(amount), 2)

    def get_limit(self, category="overall"):
        return self.limits.get(category)

    def check(self, expenses, category="overall"):
        """Return (spent, limit, remaining, percent_used) for a category ('overall' = all)."""
        limit = self.limits.get(category)
        if limit is None:
            return None
        if category == "overall":
            spent = round(sum(e.amount for e in expenses), 2)
        else:
            spent = round(sum(e.amount for e in expenses if e.category == category), 2)
        remaining = round(limit - spent, 2)
        percent = round((spent / limit) * 100, 1) if limit else 0
        return {"spent": spent, "limit": limit, "remaining": remaining, "percent_used": percent}

    def to_dict(self):
        return self.limits

    def from_dict(self, data):
        self.limits = dict(data) if data else {}


def predict_next_month(expenses):
    """
    Very simple prediction: average of each category's monthly totals
    across all months seen so far, projected as next month's estimate.
    Returns dict {category: predicted_amount}.
    """
    monthly_category_totals = defaultdict(lambda: defaultdict(float))
    months_seen = set()

    for e in expenses:
        dt = datetime.strptime(e.date, "%Y-%m-%d")
        key = (dt.year, dt.month)
        months_seen.add(key)
        monthly_category_totals[key][e.category] += e.amount

    if not months_seen:
        return {}

    num_months = len(months_seen)
    category_sums = defaultdict(float)
    for month_data in monthly_category_totals.values():
        for category, total in month_data.items():
            category_sums[category] += total

    prediction = {cat: round(total / num_months, 2) for cat, total in category_sums.items()}
    return prediction


def due_recurring_this_month(recurring_expenses, existing_expenses, year, month):
    """
    Given a list of recurring Expense templates, return the ones that
    haven't yet been logged for the given year/month (matched by category
    + description + recurring flag).
    """
    already_logged = {
        (e.category, e.description)
        for e in existing_expenses
        if datetime.strptime(e.date, "%Y-%m-%d").year == year
        and datetime.strptime(e.date, "%Y-%m-%d").month == month
    }
    due = []
    for r in recurring_expenses:
        key = (r.category, r.description)
        if key not in already_logged:
            due.append(r)
    return due
