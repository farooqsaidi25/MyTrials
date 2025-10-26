import unittest
import os
from database import (
    initialize_database,
    add_user,
    get_user,
    check_password,
    add_client,
    get_all_clients,
    add_loan_product,
    get_all_loan_products,
    apply_for_loan,
    get_loans_by_status,
    get_db_connection
)

class TestLoanManagementApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up a temporary database for testing."""
        cls.db_file = "test_loan_system.db"
        os.environ["DB_FILE"] = cls.db_file
        initialize_database()

    @classmethod
    def tearDownClass(cls):
        """Remove the temporary database after tests."""
        # Ensure connection is closed before removing
        conn = get_db_connection()
        conn.close()
        # Give a moment for the file lock to release if needed
        import time
        time.sleep(0.1)
        if os.path.exists(cls.db_file):
            os.remove(cls.db_file)
        del os.environ["DB_FILE"]

    def setUp(self):
        """Clear all tables before each test."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users")
        cursor.execute("DELETE FROM clients")
        cursor.execute("DELETE FROM loan_products")
        cursor.execute("DELETE FROM loans")
        conn.commit()
        conn.close()

    def test_add_and_get_user(self):
        """Test creating a user and verifying their credentials."""
        add_user("testofficer", "password123", "loan_officer")
        user = get_user("testofficer")
        self.assertIsNotNone(user)
        self.assertEqual(user['username'], "testofficer")
        self.assertTrue(check_password("password123", user['password_hash']))
        self.assertFalse(check_password("wrongpassword", user['password_hash']))

    def test_add_and_get_client(self):
        """Test registering a new client and retrieving the client list."""
        add_client("ID12345", "John", "Doe", "0999123456")
        clients = get_all_clients()
        self.assertEqual(len(clients), 1)
        self.assertEqual(clients.iloc[0]['national_id'], "ID12345")
        self.assertEqual(clients.iloc[0]['first_name'], "John")

    def test_duplicate_client_raises_error(self):
        """Test that adding a client with a duplicate national ID raises a ValueError."""
        add_client("ID12345", "Jane", "Doe", "0999111222")
        with self.assertRaises(ValueError):
            add_client("ID12345", "John", "Smith", "0888333444")

    def test_loan_application_process(self):
        """Test the full process of adding a product, a client, and applying for a loan."""
        # 1. Add a loan product
        # 1. Add a loan product
        add_loan_product("Personal Loan", 50000, 500000, 0.25, 12)
        products = get_all_loan_products()
        self.assertEqual(len(products), 1)
        product_id = int(products.iloc[0]['product_id']) # Cast to int

        # 2. Add a client
        add_client("ID67890", "Mary", "Poppins", "0111222333")
        clients = get_all_clients()
        self.assertEqual(len(clients), 1)
        client_id = int(clients.iloc[0]['client_id']) # Cast to int

        # 3. Apply for a loan
        apply_for_loan(client_id, product_id, 100000)

        # 4. Verify the loan is in 'pending' status
        pending_loans = get_loans_by_status('pending')
        self.assertEqual(len(pending_loans), 1)
        loan = pending_loans.iloc[0]
        self.assertEqual(loan['client_id'], client_id)
        self.assertEqual(loan['amount'], 100000)
        self.assertEqual(loan['status'], 'pending')

if __name__ == '__main__':
    unittest.main()
