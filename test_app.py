import unittest
import os
import sqlite3
from database import initialize_database, get_db_connection

class TestPettyCashApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up a temporary database for testing."""
        cls.db_file = "test_petty_cash.db"
        os.environ["DB_FILE"] = cls.db_file
        initialize_database()

    @classmethod
    def tearDownClass(cls):
        """Remove the temporary database after tests."""
        if os.path.exists(cls.db_file):
            os.remove(cls.db_file)
        del os.environ["DB_FILE"]

    def setUp(self):
        """Clear all tables before each test."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM requests")
        cursor.execute("DELETE FROM expenses")
        cursor.execute("DELETE FROM audit_trail")
        conn.commit()
        conn.close()

    def test_database_initialization(self):
        """Test that the database and tables are created."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='requests'")
        self.assertIsNotNone(cursor.fetchone())
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='expenses'")
        self.assertIsNotNone(cursor.fetchone())
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='audit_trail'")
        self.assertIsNotNone(cursor.fetchone())
        conn.close()


if __name__ == '__main__':
    unittest.main()
