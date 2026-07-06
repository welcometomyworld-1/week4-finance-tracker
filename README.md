# 💰 Personal Finance Tracker

A complete, console-based personal finance tracking application built in
Python. It lets you log expenses, categorize spending, persist data to
JSON/CSV, generate monthly reports, track budgets, and back up/restore
your data — all wrapped in a friendly menu-driven interface.

This is the **Week 4 Final Project**, combining file handling, error
handling, context managers, modular code organization, and everything
learned in Weeks 1–3 into one real-world application.

---

## 📋 Project Overview

**Goal:** Build a finance tracker that helps a user record daily
expenses, see where their money goes, stay under budget, and keep
their data safe across sessions.

**Key objectives achieved:**
- Persistent, file-based storage (no database required)
- Clean separation of concerns across modules
- Defensive programming — the app never crashes on bad input or missing files
- Useful, readable reports (including text-based charts)
- Data safety through backups and CSV exports

---

## ✨ Features

- ➕ Add, view, search, and filter expenses
- 🏷️ Categorize expenses (Food, Transport, Entertainment, Bills, Shopping, Health, Education, Other, or custom categories)
- 💾 Save data to JSON with automatic error recovery on load
- 📄 Export to / import from CSV for spreadsheet compatibility
- 📊 Monthly reports with category breakdowns and text-based bar charts
- 📈 Spending trend analysis across months
- 💵 Overall and per-category budget tracking with usage percentage
- 🔁 Recurring expenses that auto-log each month
- 🔮 Simple next-month spending prediction based on historical averages
- 🗄️ Timestamped backups with restore (latest or a chosen backup)
- ✅ Input validation everywhere (amounts, dates, categories)
- 🧪 25 automated unit tests covering the core modules

---

## 🛠️ Setup Instructions

**Requirements:** Python 3.8 or newer. No third-party packages needed
(see `requirements.txt`).

1. Clone or download this project folder.
2. Open a terminal in the project's root folder (`week4-finance-tracker/`).
3. Run the app:

   ```bash
   python run.py
   ```

   (On some systems you may need `python3 run.py`.)

4. On first run, the app automatically creates the `data/` folder and
   an empty `expenses.json` if they don't already exist.

### Running the tests

```bash
python -m unittest discover -s tests -v
```

---

## 🗂️ Code Structure

```
week4-finance-tracker/
│── finance_tracker/          # Application package
│   ├── __init__.py
│   ├── main.py                # FinanceTracker class + menu system (the "controller")
│   ├── expense.py              # Expense data class + validation
│   ├── expense_manager.py      # In-memory collection: add/remove/search/filter/aggregate
│   ├── file_handler.py         # JSON/CSV persistence, backup & restore, error handling
│   ├── reports.py              # Summaries, category breakdowns, trends, text charts
│   └── utils.py                # Validation helpers, Budget class, prediction model
│── data/
│   ├── expenses.json           # Main data file (auto-created)
│   ├── budget.json             # Saved budget limits (auto-created)
│   ├── backup/                 # Timestamped JSON backups
│   └── exports/                # CSV exports
│── tests/
│   ├── test_expense.py
│   ├── test_file_handler.py
│   └── test_reports.py
│── requirements.txt
│── README.md
│── .gitignore
└── run.py                      # Entry point — `python run.py`
```

**Why this structure?** Each module has a single, clear responsibility
(the *single responsibility principle*):
- `expense.py` only knows how to represent and validate **one** expense.
- `expense_manager.py` only knows how to manage a **collection** of expenses in memory.
- `file_handler.py` only knows how to move data **to and from disk**.
- `reports.py` only knows how to **summarize and visualize** expense data.
- `utils.py` holds small, reusable helpers shared across modules.
- `main.py` is the only module that "wires everything together" through the menu.

This means you could swap out JSON storage for a database, or add a
web front-end, by changing only `file_handler.py` / `main.py` — the
core `Expense` and `ExpenseManager` logic wouldn't need to change.

---

## 🧠 Technical Details

### Data model
Each expense is stored as a dictionary with these fields:
```json
{
  "id": 1,
  "amount": 150.0,
  "category": "Food",
  "description": "Groceries",
  "date": "2026-07-06",
  "recurring": false,
  "frequency": null
}
```

### Algorithms & data structures
- **Expense IDs** are generated with `itertools.count()` for guaranteed uniqueness within a session.
- **Category breakdown / trend analysis** use `collections.defaultdict` to accumulate totals in a single pass — O(n) over the expense list.
- **Search/filter** operations use simple linear scans (list comprehensions), which is appropriate given the expected data size (personal expense logs, not big data).
- **Prediction** (`utils.predict_next_month`) averages each category's historical monthly totals across all months seen, giving a lightweight but reasonable estimate without needing external ML libraries.
- **Text bar charts** (`reports.text_bar_chart`) scale each value proportionally to a fixed character width, so charts stay readable in any terminal.

### Error handling
- File operations always use `with open(...) as f:` context managers so files are closed even if an error occurs.
- `file_handler.py` catches `FileNotFoundError` (auto-creates a fresh file), `json.JSONDecodeError` (corrupted file recovery — returns an empty list with a warning instead of crashing), and `PermissionError` / `OSError` (clear error messages instead of stack traces).
- `expense.py` raises a custom `ExpenseValidationError` for bad amounts, categories, or dates, which `main.py` catches and reports back to the user in plain language.
- Corrupted individual records loaded from JSON are skipped (not fatal) so one bad row doesn't break the whole file.

### Backup & recovery
Backups are timestamped copies (`expenses_backup_YYYYMMDD_HHMMSS.json`)
stored in `data/backup/`, created on demand or before risky operations.
Restoring can target the latest backup or any specific one from a list.

---

## 🖥️ Visual Documentation (Sample Output)

Since this is a terminal application, sample output is shown below in
place of screenshots.

**Main Menu:**
```
============================================================
          PERSONAL FINANCE TRACKER
============================================================

========================================
              MAIN MENU
========================================
1. Add New Expense
2. View All Expenses
3. Search Expenses
4. Generate Monthly Report
5. View Category Breakdown
6. Set/Update Budget
7. Export Data to CSV
8. View Statistics
9. Backup/Restore Data
10. Recurring Expenses
11. Predict Next Month
0. Exit
========================================
```

**Monthly report with a text-based chart:**
```
Report for July 2026
Total spent: ₹450.00
Number of expenses: 2

Spending by Category
--------------------
Transport | ████████████████████████████████████████ 300.00
Food      | ████████████████████ 150.00
```

**Backup confirmation:**
```
--- BACKUP/RESTORE ---
✅ Backup created: data/backup/expenses_backup_20260706_084108.json
```

---

## 🧪 Testing Evidence

25 unit tests are provided across three test files, all passing:

```
$ python -m unittest discover -s tests -v
...
Ran 25 tests in 0.010s

OK
```

**What's covered:**
- `test_expense.py` (10 tests): valid creation, rejecting negative/zero/non-numeric amounts, rejecting empty categories and malformed dates, default date behavior, `to_dict`/`from_dict` round-tripping, recurring vs. non-recurring frequency handling.
- `test_file_handler.py` (7 tests): saving/loading JSON, auto-creating a missing data file, recovering gracefully from a corrupted JSON file, creating and restoring backups, exporting/importing CSV, and handling a missing CSV file on import.
- `test_reports.py` (8 tests): category breakdowns, monthly summaries (including an empty month), month-over-month trend totals, overall statistics (count/total/average/min/max), and text bar chart rendering (including the empty-data case).

Manual end-to-end testing was also performed by scripting simulated
menu input through `run.py`, confirming that adding expenses,
generating reports, exporting CSV, creating backups, and exiting all
work correctly together and that data persists correctly in
`data/expenses.json` between runs.

---

## 💡 Notes on File Formats

- **`data/expenses.json`** — list of expense objects (see Data model above). Used as the primary source of truth because it preserves types (numbers, booleans, nulls) exactly.
- **`data/budget.json`** — a flat object mapping category name (or `"overall"`) to a budget limit, e.g. `{"overall": 5000.0, "Food": 1200.0}`.
- **CSV exports** (`data/exports/*.csv`) — flattened, spreadsheet-friendly version of the same data, with columns `id, date, amount, category, description, recurring, frequency`. Useful for opening in Excel/Google Sheets, but note that CSV has no native boolean/null types, so `recurring` is stored as the text `True`/`False`.
- **Backups** (`data/backup/*.json`) — exact timestamped copies of `expenses.json`, named `expenses_backup_<YYYYMMDD_HHMMSS>.json`.

---

## 🚀 Possible Future Enhancements

- Multi-currency support
- A simple GUI (Tkinter) or web front-end
- Recurring expenses with custom frequencies (weekly, yearly)
- Chart export as image files (matplotlib) instead of text-only charts
- Multi-user support with separate data files per user

---

Built as part of a 4-week Python learning path (variables & control
flow → functions & data structures → OOP → file handling & final
project). 🎉
