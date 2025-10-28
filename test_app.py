import unittest
import os
import pandas as pd
from database import (
    initialize_database,
    add_product,
    get_all_products,
    record_sale,
    get_sales_history,
    delete_product,
    get_db_connection,
    add_expense,
    get_all_expenses,
    delete_expense,
)

class TestInventoryApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up a temporary database for testing."""
        cls.db_file = "test_inventory.db"
        os.environ["DB_FILE"] = cls.db_file
        initialize_database()

    @classmethod
    def tearDownClass(cls):
        """Remove the temporary database after tests."""
        if os.path.exists(cls.db_file):
            os.remove(cls.db_file)
        if "DB_FILE" in os.environ:
            del os.environ["DB_FILE"]

    def setUp(self):
        """Clear all tables before each test."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products")
        cursor.execute("DELETE FROM sales")
        cursor.execute("DELETE FROM sale_items")
        cursor.execute("DELETE FROM expenses")
        conn.commit()
        conn.close()

    def test_add_and_get_expense(self):
        """Test adding an expense and then retrieving it."""
        add_expense("Utilities", 5000.00, "Electricity bill")
        expenses = get_all_expenses()
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses.iloc[0]['category'], "Utilities")
        self.assertEqual(expenses.iloc[0]['amount'], 5000.00)

    def test_delete_expense(self):
        """Test deleting an expense."""
        add_expense("Rent", 25000.00)
        expense_to_delete = get_all_expenses().iloc[0]
        delete_expense(int(expense_to_delete['expense_id']))
        expenses_after_delete = get_all_expenses()
        self.assertTrue(expenses_after_delete.empty)

    def test_add_and_get_product(self):
        """Test adding a product and then retrieving it."""
        add_product("Test Widget", 50, 19.99, sku="TW001")
        products = get_all_products()
        self.assertEqual(len(products), 1)
        self.assertEqual(products.iloc[0]['name'], "Test Widget")

    def test_record_sale_and_update_inventory(self):
        """Test that recording a sale correctly updates product quantity."""
        add_product("Test Gadget", 10, 100.00, sku="TG001")
        product = get_all_products().iloc[0]

        cart = [{
            "product_id": int(product['product_id']),
            "name": "Test Gadget",
            "quantity": 2,
            "unit_price": 100.00,
            "subtotal": 200.00
        }]

        record_sale(cart, 200.00, "Cash")

        # Check sales history
        sales = get_sales_history()
        self.assertEqual(len(sales), 1)
        self.assertEqual(sales.iloc[0]['total_amount'], 200.00)

        # Check updated product quantity
        updated_product = get_all_products().iloc[0]
        self.assertEqual(updated_product['quantity'], 8)

    def test_delete_product(self):
        """Test deleting a product."""
        add_product("Deletable Item", 5, 10.00)
        # Ensure product is there before deleting
        products_before = get_all_products()
        self.assertEqual(len(products_before), 1)
        product_id_to_delete = products_before.iloc[0]['product_id']

        # Cast to int to be safe
        delete_product(int(product_id_to_delete))

        products_after_delete = get_all_products()
        self.assertTrue(
            products_after_delete.empty,
            f"Expected empty DataFrame, but found {len(products_after_delete)} products."
        )

if __name__ == '__main__':
    # Override the DB_FILE for testing purposes
    import database
    database.DB_FILE = "test_inventory.db"
    unittest.main()