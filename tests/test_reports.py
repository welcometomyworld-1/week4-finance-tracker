"""Unit tests for finance_tracker.reports"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from finance_tracker.expense import Expense
from finance_tracker import reports


class TestReports(unittest.TestCase):

    def setUp(self):
        self.expenses = [
            Expense(amount=100, category="Food", description="Groceries", date="2026-01-05"),
            Expense(amount=50, category="Transport", description="Bus pass", date="2026-01-10"),
            Expense(amount=200, category="Food", description="Restaurant", date="2026-01-20"),
            Expense(amount=300, category="Bills", description="Electricity", date="2026-02-01"),
        ]

    def test_category_breakdown(self):
        breakdown = reports.category_breakdown(self.expenses)
        self.assertEqual(breakdown["Food"], 300.0)
        self.assertEqual(breakdown["Transport"], 50.0)
        self.assertEqual(breakdown["Bills"], 300.0)

    def test_monthly_summary(self):
        summary = reports.monthly_summary(self.expenses, 2026, 1)
        self.assertEqual(summary["count"], 3)
        self.assertEqual(summary["total"], 350.0)
        self.assertEqual(summary["month_name"], "January")

    def test_monthly_summary_no_expenses(self):
        summary = reports.monthly_summary(self.expenses, 2025, 5)
        self.assertEqual(summary["count"], 0)
        self.assertEqual(summary["total"], 0)

    def test_trend_analysis(self):
        trend = reports.trend_analysis(self.expenses)
        self.assertEqual(trend[(2026, 1)], 350.0)
        self.assertEqual(trend[(2026, 2)], 300.0)

    def test_generate_statistics(self):
        stats = reports.generate_statistics(self.expenses)
        self.assertEqual(stats["count"], 4)
        self.assertEqual(stats["total"], 650.0)
        self.assertEqual(stats["average"], 162.5)
        self.assertEqual(stats["max"].amount, 300)

    def test_generate_statistics_empty(self):
        stats = reports.generate_statistics([])
        self.assertEqual(stats["count"], 0)
        self.assertEqual(stats["total"], 0)

    def test_text_bar_chart_no_crash_on_empty(self):
        chart = reports.text_bar_chart({}, title="Empty")
        self.assertIn("no data", chart.lower())

    def test_text_bar_chart_renders_bars(self):
        chart = reports.text_bar_chart({"Food": 100, "Transport": 50}, title="Test")
        self.assertIn("Food", chart)
        self.assertIn("Transport", chart)


if __name__ == "__main__":
    unittest.main()
