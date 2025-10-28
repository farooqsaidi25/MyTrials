import sqlite3
import pandas as pd
import os
from datetime import datetime, timedelta

# Use environment variable for test isolation, otherwise use the default DB
DB_FILE = os.environ.get("DB_FILE", "inventory.db")

# --- Utility Functions ---
def get_db_connection():
    """Creates a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def format_currency(amount):
    """Formats a number as MWK currency."""
    return f"MWK {amount:,.2f}"

# --- Database Initialization ---
def initialize_database():
    """Initializes the database by creating tables and indexes if they don't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Enable foreign key support
    cursor.execute("PRAGMA foreign_keys = ON;")

    # Create products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        sku TEXT UNIQUE,
        category TEXT,
        description TEXT,
        quantity INTEGER NOT NULL DEFAULT 0,
        unit_price REAL NOT NULL,
        cost_price REAL,
        reorder_level INTEGER DEFAULT 10,
        date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Create sales table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        customer_name TEXT,
        total_amount REAL NOT NULL,
        payment_method TEXT NOT NULL,
        notes TEXT
    )
    """)

    # Create sale_items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sale_items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        subtotal REAL NOT NULL,
        FOREIGN KEY (sale_id) REFERENCES sales(sale_id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT
    )
    """)

    # Create a trigger to update last_updated timestamp on product update
    cursor.execute("""
    CREATE TRIGGER IF NOT EXISTS update_product_timestamp
    AFTER UPDATE ON products
    FOR EACH ROW
    BEGIN
        UPDATE products SET last_updated = CURRENT_TIMESTAMP WHERE product_id = OLD.product_id;
    END;
    """)

    # Create expenses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
        expense_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        category TEXT NOT NULL,
        description TEXT,
        amount REAL NOT NULL
    )
    """)

    # Create indexes for faster queries
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_product_name ON products(name);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sale_date ON sales(sale_date);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sale_items_sale_id ON sale_items(sale_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sale_items_product_id ON sale_items(product_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_expense_date ON expenses(expense_date);")

    conn.commit()
    conn.close()


# --- Expense Management Functions ---
def add_expense(category, amount, description=None, expense_date=None):
    """Adds a new expense to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    if expense_date is None:
        expense_date = datetime.now()
    cursor.execute("""
        INSERT INTO expenses (expense_date, category, description, amount)
        VALUES (?, ?, ?, ?)
    """, (expense_date, category, description, amount))
    conn.commit()
    conn.close()

def get_all_expenses():
    """Retrieves all expenses as a pandas DataFrame."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM expenses ORDER BY expense_date DESC", conn)
    conn.close()
    return df

def delete_expense(expense_id):
    """Deletes an expense from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE expense_id = ?", (expense_id,))
    conn.commit()
    conn.close()


# --- Product Management Functions ---
def add_product(name, quantity, unit_price, sku=None, category=None, description=None, cost_price=None, reorder_level=10):
    """Adds a new product to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO products (name, sku, category, description, quantity, unit_price, cost_price, reorder_level)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, sku, category, description, quantity, unit_price, cost_price, reorder_level))
    conn.commit()
    conn.close()

def update_product(product_id, name, quantity, unit_price, sku=None, category=None, description=None, cost_price=None, reorder_level=10):
    """Updates an existing product's details."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE products
        SET name = ?, sku = ?, category = ?, description = ?, quantity = ?, unit_price = ?, cost_price = ?, reorder_level = ?
        WHERE product_id = ?
    """, (name, sku, category, description, quantity, unit_price, cost_price, reorder_level, product_id))
    conn.commit()
    conn.close()

def delete_product(product_id):
    """Deletes a product from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE product_id = ?", (product_id,))
    conn.commit()
    conn.close()

def get_all_products():
    """Retrieves all products as a pandas DataFrame."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM products ORDER BY name ASC", conn)
    conn.close()
    return df

def get_product_by_id(product_id):
    """Fetches a single product by its ID."""
    conn = get_db_connection()
    product = conn.execute("SELECT * FROM products WHERE product_id = ?", (product_id,)).fetchone()
    conn.close()
    return product

# --- Sales Management Functions ---
def record_sale(cart, total_amount, payment_method, customer_name=None, notes=None):
    """Records a new sale in a single database transaction."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 1. Insert into sales table
        cursor.execute("""
            INSERT INTO sales (customer_name, total_amount, payment_method, notes)
            VALUES (?, ?, ?, ?)
        """, (customer_name, total_amount, payment_method, notes))
        sale_id = cursor.lastrowid

        # 2. Insert into sale_items and update product quantities
        for item in cart:
            cursor.execute("""
                INSERT INTO sale_items (sale_id, product_id, quantity, unit_price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (sale_id, item['product_id'], item['quantity'], item['unit_price'], item['subtotal']))

            # 3. Decrement product quantity
            cursor.execute("""
                UPDATE products SET quantity = quantity - ? WHERE product_id = ?
            """, (item['quantity'], item['product_id']))

        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Database error: {e}")
        raise
    finally:
        conn.close()

def get_sales_history(start_date=None, end_date=None):
    """Retrieves sales history, optionally filtered by a date range."""
    conn = get_db_connection()
    query = "SELECT * FROM sales"
    params = []
    if start_date and end_date:
        query += " WHERE DATE(sale_date) BETWEEN ? AND ?"
        params.extend([start_date, end_date])
    query += " ORDER BY sale_date DESC"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def get_sale_details(sale_id):
    """Retrieves all items associated with a specific sale."""
    conn = get_db_connection()
    query = """
        SELECT si.*, p.name
        FROM sale_items si
        JOIN products p ON si.product_id = p.product_id
        WHERE si.sale_id = ?
    """
    df = pd.read_sql_query(query, conn, params=(sale_id,))
    conn.close()
    return df

# --- Dashboard & Analytics Functions ---
def get_dashboard_metrics():
    """Fetches all key metrics for the dashboard."""
    conn = get_db_connection()

    # Total Inventory Value (based on cost price)
    inv_value = conn.execute("SELECT SUM(quantity * cost_price) FROM products WHERE cost_price IS NOT NULL").fetchone()[0] or 0

    # Today's Sales
    today_str = datetime.now().strftime('%Y-%m-%d')
    today_sales = conn.execute("SELECT SUM(total_amount) FROM sales WHERE DATE(sale_date) = ?", (today_str,)).fetchone()[0] or 0

    # Total Products
    total_products = conn.execute("SELECT COUNT(product_id) FROM products").fetchone()[0] or 0

    # Low Stock Items
    low_stock_count = conn.execute("SELECT COUNT(product_id) FROM products WHERE quantity <= reorder_level").fetchone()[0] or 0

    conn.close()

    return {
        "inventory_value": inv_value,
        "today_sales": today_sales,
        "total_products": total_products,
        "low_stock_count": low_stock_count
    }

def get_sales_trend_data(days=7):
    """Fetches daily sales totals for the last N days."""
    conn = get_db_connection()
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days-1)

    query = """
        SELECT
            strftime('%Y-%m-%d', sale_date) as day,
            SUM(total_amount) as total_sales
        FROM sales
        WHERE DATE(sale_date) >= ?
        GROUP BY day
        ORDER BY day ASC
    """
    df = pd.read_sql_query(query, conn, params=(start_date.strftime('%Y-%m-%d'),))

    # Create a full date range to ensure all days are represented
    date_range = pd.to_datetime(pd.date_range(start=start_date.date(), end=end_date.date()))
    df['day'] = pd.to_datetime(df['day'])
    df = df.set_index('day').reindex(date_range, fill_value=0).reset_index()
    df = df.rename(columns={'index': 'day'})
    df['day'] = df['day'].dt.strftime('%Y-%m-%d')

    conn.close()
    return df

def get_top_selling_products(limit=5):
    """Fetches the top N selling products by quantity sold."""
    conn = get_db_connection()
    query = """
        SELECT p.name, SUM(si.quantity) as total_quantity_sold
        FROM sale_items si
        JOIN products p ON si.product_id = p.product_id
        GROUP BY p.name
        ORDER BY total_quantity_sold DESC
        LIMIT ?
    """
    df = pd.read_sql_query(query, conn, params=(limit,))
    conn.close()
    return df

def get_low_stock_products():
    """Retrieates products that are at or below their reorder level."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT name, quantity, reorder_level FROM products WHERE quantity <= reorder_level ORDER BY quantity ASC", conn)
    conn.close()
    return df

def get_sales_by_category(start_date, end_date):
    """Fetches total sales per product category for a given date range."""
    conn = get_db_connection()
    query = """
        SELECT
            COALESCE(p.category, 'Uncategorized') as category,
            SUM(si.subtotal) as total_sales
        FROM sale_items si
        JOIN sales s ON si.sale_id = s.sale_id
        JOIN products p ON si.product_id = p.product_id
        WHERE DATE(s.sale_date) BETWEEN ? AND ?
        GROUP BY category
        ORDER BY total_sales DESC
    """
    df = pd.read_sql_query(query, conn, params=[start_date, end_date])
    conn.close()
    return df

def get_monthly_expense_data():
    """Fetches total expenses for each month of the current year."""
    conn = get_db_connection()
    current_year = datetime.now().year
    query = """
        SELECT
            strftime('%Y-%m', expense_date) as month,
            SUM(amount) as total_expenses
        FROM expenses
        WHERE strftime('%Y', expense_date) = ?
        GROUP BY month
        ORDER BY month ASC
    """
    df = pd.read_sql_query(query, conn, params=(str(current_year),))

    # Ensure all months of the year are present
    if not df.empty:
        df['month'] = pd.to_datetime(df['month'])
        df = df.set_index('month').reindex(pd.date_range(f'{current_year}-01-01', f'{current_year}-12-31', freq='MS'), fill_value=0).reset_index()
        df = df.rename(columns={'index': 'month'})
        df['month'] = df['month'].dt.strftime('%Y-%m')

    conn.close()
    return df


if __name__ == '__main__':
    initialize_database()
    print("Database initialized successfully.")
    # Example of adding a product
    # add_product('Test Product', 100, 1500.00, sku='TP001', category='Testing', cost_price=1000.00)
    # print("Test product added.")
    # products_df = get_all_products()
    # print(products_df)