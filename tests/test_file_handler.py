"""Unit tests for finance_tracker.file_handler"""

import sys
import os
import shutil
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from finance_tracker import file_handler


class TestFileHandler(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.data_file = os.path.join(self.temp_dir, "expenses.json")
        self.backup_dir = os.path.join(self.temp_dir, "backup")
        self.export_dir = os.path.join(self.temp_dir, "exports")
        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(self.export_dir, exist_ok=True)

        self.sample_data = [
            {"id": 1, "amount": 100.0, "category": "Food", "description": "Lunch",
             "date": "2026-01-01", "recurring": False, "frequency": None},
            {"id": 2, "amount": 50.0, "category": "Transport", "description": "Bus",
             "date": "2026-01-02", "recurring": False, "frequency": None},
        ]

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_save_and_load_expenses(self):
        success, _ = file_handler.save_expenses(self.sample_data, self.data_file)
        self.assertTrue(success)
        loaded, _ = file_handler.load_expenses(self.data_file)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["category"], "Food")

    def test_load_missing_file_creates_new(self):
        missing_path = os.path.join(self.temp_dir, "does_not_exist.json")
        loaded, message = file_handler.load_expenses(missing_path)
        self.assertEqual(loaded, [])
        self.assertTrue(os.path.exists(missing_path))

    def test_load_corrupted_file_returns_empty(self):
        with open(self.data_file, "w") as f:
            f.write("{ this is not valid json")
        loaded, message = file_handler.load_expenses(self.data_file)
        self.assertEqual(loaded, [])
        self.assertIn("corrupted", message.lower())

    def test_backup_and_restore(self):
        file_handler.save_expenses(self.sample_data, self.data_file)
        success, message = file_handler.backup_data(self.data_file, self.backup_dir)
        self.assertTrue(success)
        backups = file_handler.list_backups(self.backup_dir)
        self.assertEqual(len(backups), 1)

        # Corrupt the main file, then restore
        with open(self.data_file, "w") as f:
            f.write("[]")
        success, message = file_handler.restore_backup(backups[0], self.backup_dir, self.data_file)
        self.assertTrue(success)
        restored, _ = file_handler.load_expenses(self.data_file)
        self.assertEqual(len(restored), 2)

    def test_backup_no_data_file(self):
        missing_path = os.path.join(self.temp_dir, "nothing.json")
        success, message = file_handler.backup_data(missing_path, self.backup_dir)
        self.assertFalse(success)

    def test_export_and_import_csv(self):
        success, message, filepath = file_handler.export_to_csv(
            self.sample_data, "test_export.csv", self.export_dir
        )
        self.assertTrue(success)
        self.assertTrue(os.path.exists(filepath))

        imported, message = file_handler.import_from_csv(filepath)
        self.assertEqual(len(imported), 2)
        self.assertAlmostEqual(imported[0]["amount"], 100.0)

    def test_import_csv_missing_file(self):
        imported, message = file_handler.import_from_csv(os.path.join(self.temp_dir, "nope.csv"))
        self.assertEqual(imported, [])
        self.assertIn("not found", message.lower())


if __name__ == "__main__":
    unittest.main()
