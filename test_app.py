import unittest
import os
from database import (
    initialize_database,
    add_user,
    verify_user,
    get_db_connection,
)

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
        os.remove(cls.db_file)
        del os.environ["DB_FILE"]

    def setUp(self):
        """Clear all tables before each test."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users")
        cursor.execute("DELETE FROM requests")
        cursor.execute("DELETE FROM expenses")
        cursor.execute("DELETE FROM audit_trail")
        conn.commit()
        conn.close()

    def test_add_and_verify_user(self):
        """Test adding a user and verifying their credentials."""
        add_user("testuser", "password123", "Employee")
        user = verify_user("testuser", "password123")
        self.assertIsNotNone(user)
        self.assertEqual(user['username'], "testuser")
        self.assertEqual(user['role'], "Employee")

    def test_verify_invalid_user(self):
        """Test that verifying a non-existent user fails."""
        user = verify_user("nonexistent", "fakepassword")
        self.assertIsNone(user)

    def test_verify_incorrect_password(self):
        """Test that verifying a user with an incorrect password fails."""
        add_user("testuser", "password123", "Employee")
        user = verify_user("testuser", "wrongpassword")
        self.assertIsNone(user)


if __name__ == '__main__':
    unittest.main()
