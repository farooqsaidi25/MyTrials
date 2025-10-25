import unittest
import os
from datetime import datetime
from database import (
    initialize_database,
    add_transaction,
    get_all_transactions,
    get_current_balance,
    get_db_connection,
    DB_FILE,
    RECEIPTS_DIR
)

class TestPettyCashApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up a temporary database for testing."""
        cls.test_db_file = "test_petty_cash.db"
        cls.test_receipts_dir = "test_receipts"

        os.environ["DB_FILE"] = f"data/{cls.test_db_file}"

        # Override the constants in the database module
        import database
        database.DB_FILE = f"data/{cls.test_db_file}"
        database.RECEIPTS_DIR = cls.test_receipts_dir

        initialize_database()

    @classmethod
    def tearDownClass(cls):
        """Remove the temporary database and receipts directory after tests."""
        db_path = f"data/{cls.test_db_file}"
        if os.path.exists(db_path):
            os.remove(db_path)

        if os.path.exists(cls.test_receipts_dir):
            for f in os.listdir(cls.test_receipts_dir):
                os.remove(os.path.join(cls.test_receipts_dir, f))
            os.rmdir(cls.test_receipts_dir)

        del os.environ["DB_FILE"]

    def setUp(self):
        """Clear all tables before each test."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transactions")
        conn.commit()
        conn.close()

    def test_initial_balance_is_zero(self):
        """Test that the balance is zero when there are no transactions."""
        self.assertEqual(get_current_balance(), 0.0)

    def test_add_acquisition(self):
        """Test adding an acquisition increases the balance."""
        add_transaction(datetime.now().date(), 'acquisition', 'Initial fund', 50000.00)
        self.assertEqual(get_current_balance(), 50000.00)

        transactions = get_all_transactions()
        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions.iloc[0]['type'], 'acquisition')

    def test_add_expense(self):
        """Test adding an expense decreases the balance."""
        add_transaction(datetime.now().date(), 'acquisition', 'Replenish', 10000.00)
        add_transaction(datetime.now().date(), 'expense', 'Office supplies', 3000.00)

        self.assertAlmostEqual(get_current_balance(), 7000.00)
        transactions = get_all_transactions()
        self.assertEqual(len(transactions), 2)

    def test_expense_exceeding_balance(self):
        """Test that an expense greater than the balance raises a ValueError."""
        add_transaction(datetime.now().date(), 'acquisition', 'Small fund', 1000.00)

        with self.assertRaises(ValueError) as context:
            add_transaction(datetime.now().date(), 'expense', 'Large purchase', 1500.00)

        self.assertTrue('Expense exceeds the current balance' in str(context.exception))
        self.assertAlmostEqual(get_current_balance(), 1000.00) # Balance should be unchanged

    def test_add_transaction_with_receipt(self):
        """Test that a transaction with a receipt saves the file."""
        # Add an initial balance to avoid error on expense
        add_transaction(datetime.now().date(), 'acquisition', 'Initial fund', 1000.00)

        receipt_content = b"This is a dummy receipt file."
        receipt_info = {"name": "receipt.txt", "bytes": receipt_content}

        add_transaction(
            datetime.now().date(),
            'expense',
            'Transport',
            500.00,
            receipt_info=receipt_info
        )

        transactions = get_all_transactions()
        self.assertIsNotNone(transactions.iloc[0]['receipt_filename'])

        # Check if the file was created
        filename = transactions.iloc[0]['receipt_filename']
        filepath = os.path.join(self.test_receipts_dir, filename)
        self.assertTrue(os.path.exists(filepath))

        # Check file content
        with open(filepath, 'rb') as f:
            self.assertEqual(f.read(), receipt_content)

    def test_get_all_transactions_order(self):
        """Test the ordering of get_all_transactions."""
        add_transaction(datetime(2023, 1, 1).date(), 'acquisition', 'First', 100)
        add_transaction(datetime(2023, 1, 2).date(), 'expense', 'Second', 50)

        df_desc = get_all_transactions(sort_by='date', ascending=False)
        self.assertEqual(df_desc.iloc[0]['description'], 'Second')

        df_asc = get_all_transactions(sort_by='date', ascending=True)
        self.assertEqual(df_asc.iloc[0]['description'], 'First')


if __name__ == '__main__':
    unittest.main()
