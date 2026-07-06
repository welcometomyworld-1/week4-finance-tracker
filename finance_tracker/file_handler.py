"""
file_handler.py
-----------------
Handles all file I/O for the Personal Finance Tracker:
- Saving / loading expenses as JSON
- Exporting / importing CSV
- Creating and restoring timestamped backups
- Graceful error handling for missing files, bad permissions, corrupt data
"""

import json
import csv
import os
import shutil
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DATA_FILE = os.path.join(DATA_DIR, "expenses.json")
BACKUP_DIR = os.path.join(DATA_DIR, "backup")
EXPORT_DIR = os.path.join(DATA_DIR, "exports")


def _ensure_dirs():
    """Make sure the data/backup/export directories exist."""
    for d in (DATA_DIR, BACKUP_DIR, EXPORT_DIR):
        os.makedirs(d, exist_ok=True)


# ----------------------------------------------------------------------
# JSON save / load
# ----------------------------------------------------------------------
def save_expenses(dict_list, filepath=DATA_FILE):
    """Save a list of expense dicts to a JSON file. Returns (success, message)."""
    _ensure_dirs()
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dict_list, f, indent=2, ensure_ascii=False)
        return True, f"Saved {len(dict_list)} expense(s) to {filepath}"
    except PermissionError:
        return False, f"Permission denied while writing to {filepath}."
    except OSError as e:
        return False, f"Could not write file {filepath}: {e}"


def load_expenses(filepath=DATA_FILE):
    """Load a list of expense dicts from JSON. Returns (dict_list, message).

    If the file doesn't exist, an empty file is created and [] is returned.
    If the file is corrupt, [] is returned along with a warning message.
    """
    _ensure_dirs()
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


# ----------------------------------------------------------------------
# Backup / restore
# ----------------------------------------------------------------------
def backup_data(filepath=DATA_FILE, backup_dir=BACKUP_DIR):
    """Create a timestamped backup copy of the data file. Returns (success, message)."""
    _ensure_dirs()
    if not os.path.exists(filepath):
        return False, "No data file exists yet to back up."
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"expenses_backup_{timestamp}.json"
    backup_path = os.path.join(backup_dir, backup_name)
    try:
        shutil.copy2(filepath, backup_path)
        return True, f"Backup created: {backup_path}"
    except OSError as e:
        return False, f"Backup failed: {e}"


def list_backups(backup_dir=BACKUP_DIR):
    """Return a sorted list of backup filenames (most recent last)."""
    _ensure_dirs()
    files = [f for f in os.listdir(backup_dir) if f.endswith(".json")]
    return sorted(files)


def restore_backup(backup_filename, backup_dir=BACKUP_DIR, filepath=DATA_FILE):
    """Restore the main data file from a chosen backup. Returns (success, message)."""
    backup_path = os.path.join(backup_dir, backup_filename)
    if not os.path.exists(backup_path):
        return False, f"Backup file not found: {backup_filename}"
    try:
        shutil.copy2(backup_path, filepath)
        return True, f"Restored data from {backup_filename}"
    except OSError as e:
        return False, f"Restore failed: {e}"


def restore_latest_backup(backup_dir=BACKUP_DIR, filepath=DATA_FILE):
    """Restore from the most recent backup available."""
    backups = list_backups(backup_dir)
    if not backups:
        return False, "No backups available to restore."
    return restore_backup(backups[-1], backup_dir, filepath)


# ----------------------------------------------------------------------
# CSV export / import
# ----------------------------------------------------------------------
CSV_FIELDS = ["id", "date", "amount", "category", "description", "recurring", "frequency"]


def export_to_csv(dict_list, filename=None, export_dir=EXPORT_DIR):
    """Export expense dicts to a CSV file. Returns (success, message, filepath)."""
    _ensure_dirs()
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"expenses_export_{timestamp}.csv"
    filepath = os.path.join(export_dir, filename)
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for row in dict_list:
                writer.writerow({k: row.get(k, "") for k in CSV_FIELDS})
        return True, f"Exported {len(dict_list)} expense(s) to {filepath}", filepath
    except OSError as e:
        return False, f"CSV export failed: {e}", None


def import_from_csv(filepath):
    """Import expense dicts from a CSV file. Returns (dict_list, message)."""
    if not os.path.exists(filepath):
        return [], f"CSV file not found: {filepath}"
    result = []
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    row["amount"] = float(row["amount"])
                    row["recurring"] = row.get("recurring", "False") in ("True", "true", "1")
                    row["id"] = int(row["id"]) if row.get("id") else None
                    result.append(row)
                except (ValueError, KeyError):
                    continue  # skip malformed rows
        return result, f"Imported {len(result)} expense(s) from {filepath}"
    except OSError as e:
        return [], f"CSV import failed: {e}"
