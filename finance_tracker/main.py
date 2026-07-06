"""
main.py
-------
Personal Finance Tracker - main application.

Wires together expense.py, expense_manager.py, file_handler.py,
reports.py and utils.py into a single menu-driven console application.
"""

from datetime import datetime

from finance_tracker.expense import Expense, ExpenseValidationError, VALID_CATEGORIES
from finance_tracker.expense_manager import ExpenseManager
from finance_tracker import file_handler
from finance_tracker import reports
from finance_tracker.utils import (
    parse_float, valid_date_string, format_currency,
    Budget, predict_next_month, due_recurring_this_month,
)


class FinanceTracker:
    def __init__(self):
        self.manager = ExpenseManager()
        self.budget = Budget()
        self._load_data()

    # ------------------------------------------------------------------
    # Startup / persistence
    # ------------------------------------------------------------------
    def _load_data(self):
        data, message = file_handler.load_expenses()
        print(message)
        expenses_data = [d for d in data if not (isinstance(d, dict) and d.get("_is_budget"))]
        self.manager.load_from_dict_list(expenses_data)

        budget_data, _ = file_handler.load_expenses(
            file_handler.DATA_FILE.replace("expenses.json", "budget.json")
        )
        if budget_data and isinstance(budget_data, dict):
            self.budget.from_dict(budget_data)

        # Auto-add due recurring expenses for the current month
        self._process_recurring()

    def _save_data(self):
        success, message = file_handler.save_expenses(self.manager.to_dict_list())
        if not success:
            print(f"⚠️  {message}")
        budget_path = file_handler.DATA_FILE.replace("expenses.json", "budget.json")
        success_b, message_b = file_handler.save_expenses(self.budget.to_dict(), budget_path)
        if not success_b:
            print(f"⚠️  {message_b}")

    def _process_recurring(self):
        now = datetime.now()
        recurring = self.manager.get_recurring()
        due = due_recurring_this_month(recurring, self.manager.expenses, now.year, now.month)
        for template in due:
            self.manager.add_expense(
                amount=template.amount,
                category=template.category,
                description=template.description,
                date=now.strftime("%Y-%m-%d"),
                recurring=True,
                frequency=template.frequency,
            )
        if due:
            print(f"🔁 Added {len(due)} recurring expense(s) for this month.")

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    def run(self):
        print("=" * 60)
        print("          PERSONAL FINANCE TRACKER")
        print("=" * 60)

        while True:
            print("\n" + "=" * 40)
            print("              MAIN MENU")
            print("=" * 40)
            print("1. Add New Expense")
            print("2. View All Expenses")
            print("3. Search Expenses")
            print("4. Generate Monthly Report")
            print("5. View Category Breakdown")
            print("6. Set/Update Budget")
            print("7. Export Data to CSV")
            print("8. View Statistics")
            print("9. Backup/Restore Data")
            print("10. Recurring Expenses")
            print("11. Predict Next Month")
            print("0. Exit")
            print("=" * 40)

            choice = input("\nEnter your choice: ").strip()

            actions = {
                "1": self.add_expense,
                "2": self.view_expenses,
                "3": self.search_expenses,
                "4": self.generate_monthly_report,
                "5": self.view_category_breakdown,
                "6": self.set_budget,
                "7": self.export_data,
                "8": self.view_statistics,
                "9": self.backup_restore,
                "10": self.manage_recurring,
                "11": self.predict_next_month_view,
            }

            if choice == "0":
                self._save_data()
                print("\n" + "=" * 60)
                print("Thank you for using Personal Finance Tracker!")
                print("Your data has been saved. Goodbye!")
                print("=" * 60)
                break
            elif choice in actions:
                actions[choice]()
                self._save_data()
            else:
                print("Invalid choice! Please enter a number from the menu.")

    # ------------------------------------------------------------------
    # Menu actions
    # ------------------------------------------------------------------
    def add_expense(self):
        print("\n--- ADD NEW EXPENSE ---")
        print(f"Suggested categories: {', '.join(VALID_CATEGORIES)}")

        amount = None
        while amount is None:
            raw = input("Amount: ").strip()
            amount = parse_float(raw)
            if amount is None or amount <= 0:
                print("Please enter a valid positive number.")
                amount = None

        category = input("Category: ").strip() or "Other"
        description = input("Description (optional): ").strip()

        date_input = input("Date (YYYY-MM-DD, blank = today): ").strip()
        date = date_input if date_input else None
        if date_input and not valid_date_string(date_input):
            print("Invalid date format, using today's date instead.")
            date = None

        recurring_input = input("Is this a recurring monthly expense? (y/N): ").strip().lower()
        recurring = recurring_input == "y"

        try:
            expense = self.manager.add_expense(
                amount=amount, category=category, description=description,
                date=date, recurring=recurring, frequency="monthly" if recurring else None,
            )
            print(f"✅ Expense added: {expense}")
        except ExpenseValidationError as e:
            print(f"❌ Could not add expense: {e}")

    def view_expenses(self):
        print("\n--- ALL EXPENSES ---")
        if not self.manager.expenses:
            print("No expenses recorded yet.")
            return
        sorted_expenses = sorted(self.manager.expenses, key=lambda e: e.date)
        for e in sorted_expenses:
            print(e)
        print(f"\nTotal: {format_currency(self.manager.get_total())} "
              f"across {self.manager.count()} expense(s).")

    def search_expenses(self):
        print("\n--- SEARCH EXPENSES ---")
        print("1. By keyword (category/description)")
        print("2. By category")
        print("3. By date range")
        print("4. By amount range")
        sub = input("Choose search type: ").strip()

        results = []
        if sub == "1":
            keyword = input("Enter keyword: ").strip()
            results = self.manager.search(keyword)
        elif sub == "2":
            category = input("Enter category: ").strip()
            results = self.manager.filter_by_category(category)
        elif sub == "3":
            start = input("Start date (YYYY-MM-DD): ").strip()
            end = input("End date (YYYY-MM-DD): ").strip()
            if valid_date_string(start) and valid_date_string(end):
                results = self.manager.filter_by_date_range(start, end)
            else:
                print("Invalid date(s) entered.")
                return
        elif sub == "4":
            min_amt = parse_float(input("Minimum amount: ").strip())
            max_amt = parse_float(input("Maximum amount: ").strip())
            if min_amt is None or max_amt is None:
                print("Invalid amount(s) entered.")
                return
            results = self.manager.filter_by_amount_range(min_amt, max_amt)
        else:
            print("Invalid choice.")
            return

        if not results:
            print("No matching expenses found.")
        else:
            for e in sorted(results, key=lambda e: e.date):
                print(e)
            print(f"\n{len(results)} result(s) found, total {format_currency(sum(e.amount for e in results))}")

    def generate_monthly_report(self):
        print("\n--- MONTHLY REPORT ---")
        raw = input("Enter year and month (YYYY-MM, blank = current): ").strip()
        if raw:
            try:
                year, month = map(int, raw.split("-"))
            except ValueError:
                print("Invalid format. Use YYYY-MM.")
                return
        else:
            now = datetime.now()
            year, month = now.year, now.month

        summary = reports.monthly_summary(self.manager.expenses, year, month)
        print(f"\nReport for {summary['month_name']} {summary['year']}")
        print(f"Total spent: {format_currency(summary['total'])}")
        print(f"Number of expenses: {summary['count']}")
        if summary["by_category"]:
            print()
            print(reports.text_bar_chart(summary["by_category"], title="Spending by Category"))
        else:
            print("No expenses recorded for this month.")

        budget_check = self.budget.check(summary["expenses"], "overall")
        if budget_check:
            print(f"\nBudget: {format_currency(budget_check['limit'])} | "
                  f"Spent: {format_currency(budget_check['spent'])} "
                  f"({budget_check['percent_used']}%) | "
                  f"Remaining: {format_currency(budget_check['remaining'])}")

    def view_category_breakdown(self):
        print("\n--- CATEGORY BREAKDOWN ---")
        if not self.manager.expenses:
            print("No expenses recorded yet.")
            return
        print(reports.category_chart(self.manager.expenses))

    def set_budget(self):
        print("\n--- SET/UPDATE BUDGET ---")
        print("1. Overall monthly budget")
        print("2. Category-specific budget")
        sub = input("Choose: ").strip()

        category = "overall"
        if sub == "2":
            category = input("Category name: ").strip().title()

        amount = parse_float(input("Budget amount: ").strip())
        if amount is None or amount <= 0:
            print("Invalid amount.")
            return
        try:
            self.budget.set_limit(amount, category)
            print(f"✅ Budget for '{category}' set to {format_currency(amount)}")
        except ValueError as e:
            print(f"❌ {e}")

    def export_data(self):
        print("\n--- EXPORT DATA ---")
        success, message, filepath = file_handler.export_to_csv(self.manager.to_dict_list())
        print(("✅ " if success else "❌ ") + message)

    def view_statistics(self):
        print("\n--- STATISTICS ---")
        stats = reports.generate_statistics(self.manager.expenses)
        if stats["count"] == 0:
            print("No expenses recorded yet.")
            return
        print(f"Total expenses recorded: {stats['count']}")
        print(f"Total spent: {format_currency(stats['total'])}")
        print(f"Average expense: {format_currency(stats['average'])}")
        print(f"Smallest expense: {stats['min']}")
        print(f"Largest expense: {stats['max']}")
        print()
        print(reports.trend_chart(self.manager.expenses))

    def backup_restore(self):
        print("\n--- BACKUP/RESTORE ---")
        print("1. Create backup now")
        print("2. Restore from latest backup")
        print("3. Restore from a specific backup")
        print("4. List backups")
        sub = input("Choose: ").strip()

        if sub == "1":
            success, message = file_handler.backup_data()
            print(("✅ " if success else "❌ ") + message)
        elif sub == "2":
            confirm = input("This will overwrite current data. Continue? (y/N): ").strip().lower()
            if confirm == "y":
                success, message = file_handler.restore_latest_backup()
                print(("✅ " if success else "❌ ") + message)
                if success:
                    self._load_data()
        elif sub == "3":
            backups = file_handler.list_backups()
            if not backups:
                print("No backups found.")
                return
            for i, b in enumerate(backups, 1):
                print(f"{i}. {b}")
            idx = input("Choose a backup number: ").strip()
            if idx.isdigit() and 1 <= int(idx) <= len(backups):
                success, message = file_handler.restore_backup(backups[int(idx) - 1])
                print(("✅ " if success else "❌ ") + message)
                if success:
                    self._load_data()
            else:
                print("Invalid selection.")
        elif sub == "4":
            backups = file_handler.list_backups()
            if not backups:
                print("No backups found.")
            else:
                for b in backups:
                    print(b)
        else:
            print("Invalid choice.")

    def manage_recurring(self):
        print("\n--- RECURRING EXPENSES ---")
        recurring = self.manager.get_recurring()
        if not recurring:
            print("No recurring expenses set up. Add one via 'Add New Expense' and answer 'y' to recurring.")
            return
        for e in recurring:
            print(e)

    def predict_next_month_view(self):
        print("\n--- PREDICTED NEXT MONTH SPENDING ---")
        prediction = predict_next_month(self.manager.expenses)
        if not prediction:
            print("Not enough data to make a prediction yet.")
            return
        print(reports.text_bar_chart(prediction, title="Predicted Spending by Category"))
        total = sum(prediction.values())
        print(f"\nPredicted total for next month: {format_currency(total)}")


def main():
    tracker = FinanceTracker()
    tracker.run()


if __name__ == "__main__":
    main()
