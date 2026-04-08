import unittest
from pathlib import Path
from unittest.mock import patch
import tracker


# use a temporary file so tests never touch your real expenses.json
TEST_DATA_FILE = Path("test_expenses.json")


class TestExpenseTracker(unittest.TestCase):

    def setUp(self):
        """Runs before EACH test — points tracker at a fresh temp file."""
        tracker.DATA_FILE = TEST_DATA_FILE
        # start each test with a clean slate
        if TEST_DATA_FILE.exists():
            TEST_DATA_FILE.unlink()

    def tearDown(self):
        """Runs after EACH test — cleans up the temp file."""
        if TEST_DATA_FILE.exists():
            TEST_DATA_FILE.unlink()

    # ---- add_expense tests ----

    def test_add_expense_creates_entry(self):
        """Adding an expense should save it to the file."""
        add_result = tracker.add_expense(12.50, "food", "lunch burrito")
        expenses = tracker.load_expenses()
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["amount"], 12.50)
        self.assertEqual(expenses[0]["category"], "food")
        self.assertEqual(expenses[0]["note"], "lunch burrito")

    def test_add_expense_assigns_id_1_first(self):
        """The first expense should get ID 1."""
        tracker.add_expense(10.00, "food")
        expenses = tracker.load_expenses()
        self.assertEqual(expenses[0]["id"], 1)

    def test_add_multiple_expenses(self):
        """Adding multiple expenses should give each a unique ID."""
        tracker.add_expense(10.00, "food")
        tracker.add_expense(20.00, "transport")
        tracker.add_expense(30.00, "utilities")
        expenses = tracker.load_expenses()
        self.assertEqual(len(expenses), 3)
        ids = [exp["id"] for exp in expenses]
        self.assertEqual(ids, [1, 2, 3])

    def test_add_negative_amount_rejected(self):
        """Negative amounts should not create an entry."""
        tracker.add_expense(-5.00, "food")
        expenses = tracker.load_expenses()
        self.assertEqual(len(expenses), 0)

    def test_add_zero_amount_rejected(self):
        """Zero amount should not create an entry."""
        tracker.add_expense(0, "food")
        expenses = tracker.load_expenses()
        self.assertEqual(len(expenses), 0)

    def test_add_default_note_is_empty(self):
        """Omitting the note should default to an empty string."""
        tracker.add_expense(10.00, "food")
        expenses = tracker.load_expenses()
        self.assertEqual(expenses[0]["note"], "")

    # ---- ID uniqueness tests ----

    def test_ids_unique_after_deletion(self):
        """After deleting an expense, the next ID should not reuse the deleted one."""
        tracker.add_expense(10.00, "food")   # id 1
        tracker.add_expense(20.00, "food")   # id 2
        tracker.delete_expenses(1)            # remove id 1
        tracker.add_expense(30.00, "food")   # should be id 3, NOT id 2
        expenses = tracker.load_expenses()
        ids = [exp["id"] for exp in expenses]
        self.assertEqual(len(set(ids)), len(ids))  # all IDs unique
        self.assertNotIn(1, ids)                    # id 1 is gone
        self.assertIn(3, ids)                       # new entry got id 3

    # ---- delete_expenses tests ----

    def test_delete_removes_correct_expense(self):
        """Deleting by ID should only remove that one expense."""
        tracker.add_expense(10.00, "food")
        tracker.add_expense(20.00, "transport")
        tracker.delete_expenses(1)
        expenses = tracker.load_expenses()
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["id"], 2)

    def test_delete_nonexistent_id(self):
        """Deleting an ID that doesn't exist should not change the data."""
        tracker.add_expense(10.00, "food")
        tracker.delete_expenses(999)
        expenses = tracker.load_expenses()
        self.assertEqual(len(expenses), 1)

    # ---- load/save tests ----

    def test_load_empty_when_no_file(self):
        """Loading when no file exists should return an empty list."""
        expenses = tracker.load_expenses()
        self.assertEqual(expenses, [])

    def test_save_and_load_roundtrip(self):
        """Data saved should be identical when loaded back."""
        data = [{"id": 1, "date": "2026-04-07", "amount": 5.00, "category": "test", "note": ""}]
        tracker.save_expenses(data)
        loaded = tracker.load_expenses()
        self.assertEqual(data, loaded)

    # ---- list_expenses tests ----

    @patch("builtins.print")
    def test_list_expenses_empty(self, mock_print):
        """Listing with no data should print a 'no expenses' message."""
        tracker.list_expenses("", "")
        mock_print.assert_called_with("No expenses recorded.")

    @patch("builtins.print")
    def test_list_filters_by_category(self, mock_print):
        """Listing with a category filter should only show matching entries."""
        tracker.add_expense(10.00, "food", "tacos")
        tracker.add_expense(50.00, "transport", "gas")
        mock_print.reset_mock()
        tracker.list_expenses("food", "")
        # should have printed exactly 1 expense line (the food one)
        self.assertEqual(mock_print.call_count, 1)
        self.assertIn("food", mock_print.call_args[0][0])

    @patch("builtins.print")
    def test_list_filters_by_month(self, mock_print):
        """Listing with a month filter should only show matching entries."""
        tracker.add_expense(10.00, "food", "tacos")
        mock_print.reset_mock()
        # filter by a month that won't match today's date
        tracker.list_expenses("", "1999-01")
        mock_print.assert_called_with("nothing was recorded. Check format")

    # ---- load error handling tests ----

    def test_load_corrupted_json(self):
        """A corrupted JSON file should return an empty list instead of crashing."""
        TEST_DATA_FILE.write_text("this is not valid json!!!")
        expenses = tracker.load_expenses()
        self.assertEqual(expenses, [])

    # ---- summary_expenses tests ----

    @patch("builtins.print")
    def test_summary_totals_correctly(self, mock_print):
        """Summary should show correct totals per category."""
        tracker.add_expense(10.00, "food")
        tracker.add_expense(20.00, "food")
        tracker.add_expense(50.00, "transport")
        mock_print.reset_mock()
        tracker.summary_expenses()
        # collect all printed strings
        printed = [call[0][0] for call in mock_print.call_args_list]
        self.assertIn("food: $30.00", printed)
        self.assertIn("transport: $50.00", printed)
        self.assertIn("Total: $80.00", printed)


if __name__ == "__main__":
    unittest.main()
