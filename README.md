# 💰 Personal Finance Tracker

A complete, console-based personal finance tracking application built in
Python. It lets you log expenses, categorize spending, persist data to
JSON/CSV, generate monthly reports, track budgets, and back up/restore
your data — all wrapped in a friendly menu-driven interface.

This is the **Week 4 Final Project**, combining file handling, error
handling, context managers, and modular code organization — everything
learned across Weeks 1–4 — into one real-world application.

---

## 📋 Project Overview

**Goal:** Build a finance tracker that helps a user record daily
expenses, see where their money goes, stay under budget, and keep
their data safe across sessions — without losing anything if the
program closes, a file goes missing, or bad input is typed in.

**Key objectives achieved:**
- Persistent, file-based storage (no database required)
- Clean separation of concerns across modules (each file does one job)
- Defensive programming — the app never crashes on bad input or missing/corrupt files
- Useful, readable reports (including text-based charts)
- Data safety through timestamped backups and CSV exports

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
(see `requirements.txt` — everything uses Python's standard library).

1. Clone or download this project folder.
2. Open a terminal in the project's root folder (`week4-finance-tracker/`).
3. Run the app:

   ```bash
   python run.py
   ```

   (On some systems you may need `python3 run.py`.)

4. On first run, the app automatically creates the `data/` folder and
   an empty `expenses.json` if they don't already exist — you don't
   need to set anything up manually.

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

**Why this structure?** Each module has a single, clear job — this is
the *single responsibility principle*. If you wanted to swap JSON
storage for a database, or add a web front-end, you would only touch
`file_handler.py` / `main.py`. The core `Expense` and `ExpenseManager`
logic wouldn't need to change at all, because they don't know or care
*how* data gets saved — that's someone else's job.

---

## 🧭 How the App Works — Architecture & Data Flow

Think of the app as four layers, each only talking to the layer
directly below it:

```
┌─────────────────────────────────────────────────────────────┐
│  main.py            → the MENU / user interaction layer      │
│  (asks questions, shows results, never touches raw files)     │
└───────────────┬─────────────────────────────────────────────┘
                │  calls
                ▼
┌─────────────────────────────────────────────────────────────┐
│  expense_manager.py → the IN-MEMORY DATA layer                │
│  (holds the list of Expense objects, adds/removes/searches)  │
└───────────────┬─────────────────────────────────────────────┘
                │  each item is a
                ▼
┌─────────────────────────────────────────────────────────────┐
│  expense.py         → the SINGLE RECORD layer                 │
│  (validates one expense: is the amount > 0? is the date real?)│
└─────────────────────────────────────────────────────────────┘

        (separately, main.py also calls...)

┌─────────────────────────────────────────────────────────────┐
│  file_handler.py    → the DISK / PERSISTENCE layer            │
│  (turns the in-memory list into JSON/CSV on disk, and back)   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  reports.py / utils.py → the ANALYSIS layer                   │
│  (takes the in-memory list and produces summaries/charts)     │
└─────────────────────────────────────────────────────────────┘
```

**Why layer it this way?** Because it mirrors how real bugs happen:
- If a report number looks wrong → the bug is in `reports.py`.
- If data disappears after restarting → the bug is in `file_handler.py`.
- If an expense won't save because of "bad data" → the bug is in `expense.py`'s validation.

Keeping these separate means you can test and fix each piece
independently, instead of hunting through one giant file.

### Walkthrough: what happens when you "Add New Expense"

This is the most important flow in the app, so here's exactly what
happens, step by step:

1. **`main.py` → `add_expense()`** asks the user for amount, category,
   description, date, and whether it's recurring. It does a *first
   pass* of input cleanup (e.g. re-prompting if amount isn't a number).

2. It calls **`expense_manager.py` → `ExpenseManager.add_expense(...)`**,
   passing in the raw values.

3. `ExpenseManager.add_expense()` doesn't do validation itself — it
   delegates to **`expense.py` → `Expense.__init__()`**, which is the
   *only* place that decides what counts as a "valid" expense:
   - `_validate_amount()` — must convert to a positive float
   - `_validate_category()` — must be a non-empty string
   - `_validate_date()` — must match `YYYY-MM-DD`, or defaults to today

   If any of these fail, an `ExpenseValidationError` is raised.

4. Back in `main.py`, that error is caught in a `try/except` block and
   shown to the user as a friendly message (`❌ Could not add expense: ...`)
   instead of a scary Python traceback.

5. If validation succeeds, the new `Expense` object is appended to
   `ExpenseManager.expenses` (an in-memory Python list) — **nothing is
   written to disk yet.**

6. After *every* menu action, `main.py`'s main loop calls
   **`self._save_data()`**, which calls
   **`file_handler.py` → `save_expenses(...)`**. This converts every
   `Expense` object back into a plain dictionary (`to_dict_list()`)
   and writes the whole list to `data/expenses.json` using a `with
   open(...) as f:` context manager (so the file is always closed
   properly, even if something goes wrong mid-write).

So the journey is:
**user input → validated Expense object → in-memory list → JSON file
on disk**, and the reverse happens on startup (**JSON file → list of
dicts → validated Expense objects → in-memory list**) inside
`_load_data()`.

---

## 🧠 Module-by-Module Deep Dive

### 1. `expense.py` — the "what is a valid expense" rulebook

This file defines **one** class, `Expense`, and nothing else touches
its validation rules. Example:

```python
@staticmethod
def _validate_amount(amount):
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise ExpenseValidationError(f"Invalid amount: {amount!r}. Must be a number.")
    if amount <= 0:
        raise ExpenseValidationError("Amount must be greater than zero.")
    return round(amount, 2)
```

**Logic:** first try to convert whatever was typed into a `float`
(catches things like `"abc"` or `None`). Then check it's positive
(catches `0` or `-50`, which don't make sense as an expense). Rounding
to 2 decimal places avoids floating-point weirdness like `19.999999999`.

The same pattern (convert → check → raise a clear error) is repeated
for category and date, so all three validations "feel" the same and
are easy to extend later.

### 2. `expense_manager.py` — the "collection of expenses" toolbox

This class doesn't know anything about files or the menu — it only
knows how to manage a Python list of `Expense` objects. For example,
`search()`:

```python
def search(self, keyword):
    keyword = keyword.lower()
    return [e for e in self.expenses
            if keyword in e.description.lower() or keyword in e.category.lower()]
```

**Logic:** lower-case both the search term and the text being checked,
so the search is case-insensitive (`"food"` matches `"Food"`). A list
comprehension is used because it's the clearest, most Pythonic way to
filter a list — no manual loop with `.append()` needed.

Aggregate functions like `get_total()` follow the same idea:

```python
def get_total(self, expenses=None):
    expenses = expenses if expenses is not None else self.expenses
    return round(sum(e.amount for e in expenses), 2)
```

**Logic:** the optional `expenses` parameter lets *other* code (like
`reports.py`) reuse this same total function on a filtered subset
(e.g. "just this month's expenses") instead of duplicating the sum
logic elsewhere.

### 3. `file_handler.py` — the "talk to the disk safely" layer

This is the most defensive module in the project, because file
operations are the most likely place for real-world things to go
wrong (missing files, no permissions, corrupted data). Example —
loading data:

```python
def load_expenses(filepath=DATA_FILE):
    if not os.path.exists(filepath):
        save_expenses([], filepath)
        return [], f"No existing data file found. Created a new one at {filepath}."
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return [], "Data file was empty."
            data = json.loads(content)
            if not isinstance(data, list):
                return [], "Data file format is invalid (expected a list). Starting fresh."
            return data, f"Loaded {len(data)} expense(s) from {filepath}"
    except json.JSONDecodeError:
        return [], f"Data file {filepath} is corrupted and could not be read."
    except PermissionError:
        return [], f"Permission denied while reading {filepath}."
    except OSError as e:
        return [], f"Could not read file {filepath}: {e}"
```

**Logic, step by step:**
- **File doesn't exist** (first run, or user deleted it) → don't
  crash, just create a fresh empty file and carry on.
- **File exists but is empty** → return an empty list, not an error.
- **File exists but isn't valid JSON** (someone edited it badly, or it
  got cut off mid-write) → `json.JSONDecodeError` is caught
  specifically, so the app tells the user clearly *"this file is
  corrupted"* instead of crashing with a raw traceback.
- **File exists but contains the wrong *shape* of JSON** (e.g. a
  number instead of a list) → caught with an `isinstance` check.
- **No permission to read the file** → caught separately so the
  message is accurate ("permission denied", not "corrupted").

Every function in this module returns a `(result, message)` tuple —
this is a deliberate design choice so `main.py` never has to guess
whether something worked; it always gets a plain-English message it
can show the user.

Backups follow the same "never trust the environment" philosophy —
`backup_data()` checks the source file exists *before* trying to copy
it, and names each backup with a timestamp
(`expenses_backup_20260706_084108.json`) so restoring an old backup
never overwrites a newer one by accident.

### 4. `reports.py` — turning raw data into insight

The core trick used throughout this module is `collections.defaultdict`,
which avoids writing `if key not in dict: dict[key] = 0` everywhere:

```python
def category_breakdown(expenses):
    totals = defaultdict(float)
    for e in expenses:
        totals[e.category] += e.amount
    sorted_items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    return {cat: round(amt, 2) for cat, amt in sorted_items}
```

**Logic:** walk through every expense once (`O(n)` — efficient even
for a large expense history), adding its amount into a running total
for its category. `defaultdict(float)` means a brand-new category
automatically starts at `0.0` instead of raising a `KeyError`. Sorting
by value (descending) means the biggest spending category always
shows up first in reports — which is usually what a user actually
wants to see.

The text bar chart function scales every value against the *largest*
value in the dataset, so the chart always fits the terminal width
no matter how big or small the numbers are:

```python
bar_len = int((value / max_value) * width)
```

### 5. `utils.py` — small helpers + the prediction model

The "next month prediction" is intentionally simple (no external ML
library needed) but still genuinely useful:

```python
def predict_next_month(expenses):
    monthly_category_totals = defaultdict(lambda: defaultdict(float))
    months_seen = set()
    for e in expenses:
        dt = datetime.strptime(e.date, "%Y-%m-%d")
        key = (dt.year, dt.month)
        months_seen.add(key)
        monthly_category_totals[key][e.category] += e.amount
    ...
    prediction = {cat: round(total / num_months, 2) for cat, total in category_sums.items()}
```

**Logic:** group every expense by *(year, month, category)*, sum
amounts within each group, then divide each category's grand total by
the number of distinct months seen. This gives the **average monthly
spend per category** — a reasonable, explainable prediction (as
opposed to a "black box" model) that a beginner-level project can
justify and defend in a viva/interview.

### 6. `main.py` — the glue, not the logic

Deliberately, `main.py` contains almost **no business logic** — no
validation rules, no math, no file-format details. It only:
1. Asks the user questions (`input(...)`)
2. Calls the right function in the right module
3. Prints the result / catches errors for a friendly message
4. Saves data after every action (so nothing is ever lost if the
   program is closed unexpectedly — there's no separate "save" step
   the user has to remember to click)

This is intentional: if the menu wording needs to change, you only
edit `main.py`; if the *rules* need to change, you edit exactly one
other file, never both at once.

---

## ⚠️ Error Handling Philosophy

Three principles applied consistently across the whole project:

1. **Fail loud in code, fail soft for the user.** Internally, invalid
   data raises a real Python exception (`ExpenseValidationError`,
   `json.JSONDecodeError`, etc.) so bugs are easy to trace during
   development. But `main.py` always catches these and shows a plain
   English message — the user never sees a stack trace.
2. **Never lose more data than necessary.** A single corrupted record
   inside `expenses.json` is skipped, not fatal — the rest of the file
   still loads. A missing file is recreated empty rather than crashing
   the whole app.
3. **`with open(...)` everywhere.** Every single file read/write in
   the project uses a context manager, so files are always closed
   properly — even if an exception happens partway through — matching
   the Week 4 lesson on proper resource management.

---

## 🖥️ Sample Output (in place of screenshots)

Since this is a terminal application, sample output is shown below to
demonstrate real behavior.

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

**What's covered, and why each group matters:**

- **`test_expense.py` (10 tests)** — the validation rules are the
  foundation everything else depends on, so this file checks every
  rejection path (negative amount, zero amount, non-numeric amount,
  empty category, bad date format) as well as the "happy path"
  (valid creation, `to_dict`/`from_dict` round-tripping, recurring vs.
  non-recurring behavior).
- **`test_file_handler.py` (7 tests)** — because this module talks to
  the real filesystem, tests use Python's `tempfile.mkdtemp()` to
  create a throwaway directory for each test (cleaned up in
  `tearDown()`), so tests never touch or risk the real `data/` folder.
  Covers: normal save/load, auto-creating a missing file, recovering
  from a corrupted JSON file, backup creation + restore, and CSV
  export/import (including a missing CSV file).
- **`test_reports.py` (8 tests)** — checks that the math is actually
  correct (category totals, monthly totals, averages, min/max), plus
  edge cases like an empty expense list or an empty chart, which are
  exactly the kind of "silly edge case" that crashes real programs if
  untested.

Manual end-to-end testing was also performed by scripting simulated
menu input through `run.py` (adding two expenses, generating a
monthly report, exporting to CSV, creating a backup, then exiting)
and confirming the data in `data/expenses.json` was correct and
persisted between runs.

---

## 💡 Notes on File Formats

- **`data/expenses.json`** — a list of expense objects (see Data model
  below). Chosen as the source of truth because JSON preserves real
  types (numbers stay numbers, `true`/`false` stay booleans, `null`
  stays null) — nothing has to be re-parsed from text.
- **`data/budget.json`** — a flat object mapping category name (or
  `"overall"`) to a budget limit, e.g. `{"overall": 5000.0, "Food": 1200.0}`.
- **CSV exports** (`data/exports/*.csv`) — a flattened, spreadsheet-
  friendly version of the same data, columns:
  `id, date, amount, category, description, recurring, frequency`.
  Useful for opening in Excel/Google Sheets — but note CSV has no
  native boolean/null type, so `recurring` is written as the text
  `True`/`False` and re-parsed back into a real boolean on import.
- **Backups** (`data/backup/*.json`) — exact timestamped copies of
  `expenses.json`, named `expenses_backup_<YYYYMMDD_HHMMSS>.json`, so
  multiple backups never collide or overwrite each other.

### Data model reference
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
