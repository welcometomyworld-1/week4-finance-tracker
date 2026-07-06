"""
reports.py
-----------
Generates monthly summaries, category breakdowns, spending trends,
overall statistics, and simple text-based bar chart visualizations.
"""

from datetime import datetime
from collections import defaultdict
import calendar


def monthly_summary(expenses, year, month):
    """Return a dict summarizing all expenses for a given year/month."""
    month_expenses = [
        e for e in expenses
        if datetime.strptime(e.date, "%Y-%m-%d").year == year
        and datetime.strptime(e.date, "%Y-%m-%d").month == month
    ]
    total = round(sum(e.amount for e in month_expenses), 2)
    by_category = category_breakdown(month_expenses)
    month_name = calendar.month_name[month]
    return {
        "year": year,
        "month": month,
        "month_name": month_name,
        "total": total,
        "count": len(month_expenses),
        "by_category": by_category,
        "expenses": month_expenses,
    }


def category_breakdown(expenses):
    """Return dict {category: total_amount}, sorted descending by amount."""
    totals = defaultdict(float)
    for e in expenses:
        totals[e.category] += e.amount
    sorted_items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    return {cat: round(amt, 2) for cat, amt in sorted_items}


def trend_analysis(expenses):
    """Return dict {(year, month): total_amount} sorted chronologically."""
    totals = defaultdict(float)
    for e in expenses:
        dt = datetime.strptime(e.date, "%Y-%m-%d")
        totals[(dt.year, dt.month)] += e.amount
    sorted_keys = sorted(totals.keys())
    return {k: round(totals[k], 2) for k in sorted_keys}


def generate_statistics(expenses):
    """Return overall statistics: count, total, average, min, max expense."""
    if not expenses:
        return {"count": 0, "total": 0, "average": 0, "min": None, "max": None}
    amounts = [e.amount for e in expenses]
    total = round(sum(amounts), 2)
    return {
        "count": len(expenses),
        "total": total,
        "average": round(total / len(expenses), 2),
        "min": min(expenses, key=lambda e: e.amount),
        "max": max(expenses, key=lambda e: e.amount),
    }


def text_bar_chart(data, title="Chart", bar_char="█", width=40):
    """
    Render a simple text-based horizontal bar chart.
    `data` is a dict {label: value}. Returns a printable string.
    """
    if not data:
        return f"{title}\n(no data to display)"

    lines = [title, "-" * len(title)]
    max_value = max(data.values()) if data.values() else 1
    max_value = max_value or 1  # avoid division by zero
    label_width = max(len(str(label)) for label in data) if data else 10

    for label, value in data.items():
        bar_len = int((value / max_value) * width) if max_value else 0
        bar = bar_char * bar_len
        lines.append(f"{str(label):<{label_width}} | {bar} {value:,.2f}")
    return "\n".join(lines)


def trend_chart(expenses, width=40):
    """Convenience wrapper: monthly trend as a text bar chart."""
    trend = trend_analysis(expenses)
    labeled = {f"{calendar.month_abbr[m]} {y}": v for (y, m), v in trend.items()}
    return text_bar_chart(labeled, title="Monthly Spending Trend", width=width)


def category_chart(expenses, width=40):
    """Convenience wrapper: category breakdown as a text bar chart."""
    breakdown = category_breakdown(expenses)
    return text_bar_chart(breakdown, title="Category Breakdown", width=width)
