import sqlite3
import pandas as pd
import os
import bcrypt
from datetime import datetime

# --- Database Configuration ---
DB_FILE = os.environ.get("DB_FILE", "loan_management.db")

# --- Utility Functions ---
def get_db_connection():
    """Creates a connection to the SQLite database."""
    db_file = os.environ.get("DB_FILE", "loan_management.db")
    conn = sqlite3.connect(db_file, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def hash_password(password):
    """Hashes a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(password, hashed):
    """Checks a password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

# --- Database Initialization ---
def initialize_database():
    """Initializes the database with the required schema for the loan management system."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Drop old tables if they exist (for a clean start)
    cursor.execute("DROP TABLE IF EXISTS sale_items;")
    cursor.execute("DROP TABLE IF EXISTS sales;")
    cursor.execute("DROP TABLE IF EXISTS products;")

    # --- Create Core Tables ---

    # Users Table (for authentication and roles)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('loan_officer', 'supervisor', 'cashier', 'admin')),
        branch_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Clients Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clients (
        client_id INTEGER PRIMARY KEY AUTOINCREMENT,
        national_id TEXT UNIQUE NOT NULL,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        phone_number TEXT NOT NULL,
        address TEXT,
        registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        crb_status TEXT DEFAULT 'Clear'
    )
    """)

    # Loan Products Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS loan_products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        min_amount REAL NOT NULL,
        max_amount REAL NOT NULL,
        interest_rate REAL NOT NULL, -- Annual interest rate
        term_months INTEGER NOT NULL,
        is_active BOOLEAN DEFAULT TRUE
    )
    """)

    # Loans Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS loans (
        loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        amount REAL NOT NULL,
        term INTEGER NOT NULL, -- in months
        interest_rate REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected', 'disbursed', 'active', 'paid_off', 'defaulted')),
        application_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        approval_date TIMESTAMP,
        disbursement_date TIMESTAMP,
        FOREIGN KEY (client_id) REFERENCES clients(client_id),
        FOREIGN KEY (product_id) REFERENCES loan_products(product_id)
    )
    """)

    # Repayments Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS repayments (
        repayment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        loan_id INTEGER NOT NULL,
        amount_paid REAL NOT NULL,
        payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        penalty_amount REAL DEFAULT 0,
        FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
    )
    """)

    # Create indexes for performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_client_national_id ON clients(national_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_loan_status ON loans(status);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_loan_client_id ON loans(client_id);")


    conn.commit()
    conn.close()

# --- Client Management Functions ---
def add_client(national_id, first_name, last_name, phone_number, address=None):
    """Adds a new client to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO clients (national_id, first_name, last_name, phone_number, address) VALUES (?, ?, ?, ?, ?)",
            (national_id, first_name, last_name, phone_number, address)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        raise ValueError(f"Client with National ID '{national_id}' already exists.")
    finally:
        conn.close()

def get_all_clients():
    """Retrieves all clients as a pandas DataFrame."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM clients ORDER BY last_name, first_name", conn)
    conn.close()
    return df

# --- Loan Product Management ---
def add_loan_product(name, min_amount, max_amount, interest_rate, term_months):
    """Adds a new loan product."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO loan_products (name, min_amount, max_amount, interest_rate, term_months) VALUES (?, ?, ?, ?, ?)",
        (name, min_amount, max_amount, interest_rate, term_months)
    )
    conn.commit()
    conn.close()

def get_all_loan_products():
    """Retrieves all active loan products."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM loan_products WHERE is_active = TRUE", conn)
    conn.close()
    return df

# --- Loan Management Functions ---
def apply_for_loan(client_id, product_id, amount):
    """Creates a new loan application."""
    # For simplicity, we'll pull term and rate from the product
    conn = get_db_connection()
    product = pd.read_sql_query("SELECT * FROM loan_products WHERE product_id = ?", conn, params=(product_id,)).iloc[0]

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO loans (client_id, product_id, amount, term, interest_rate) VALUES (?, ?, ?, ?, ?)",
        (client_id, product_id, amount, product['term_months'], product['interest_rate'])
    )
    conn.commit()
    conn.close()

def get_loans_by_status(status='pending'):
    """Retrieves all loans with a given status."""
    conn = get_db_connection()
    query = """
        SELECT l.*, c.first_name, c.last_name, p.name as product_name
        FROM loans l
        JOIN clients c ON l.client_id = c.client_id
        JOIN loan_products p ON l.product_id = p.product_id
        WHERE l.status = ?
        ORDER BY l.application_date ASC
    """
    df = pd.read_sql_query(query, conn, params=(status,))
    conn.close()
    return df

def update_loan_status(loan_id, new_status):
    """Updates the status of a loan (e.g., 'approved', 'disbursed')."""
    conn = get_db_connection()
    cursor = conn.cursor()

    update_field = ""
    if new_status == 'approved':
        update_field = ", approval_date = CURRENT_TIMESTAMP"
    elif new_status == 'disbursed':
        update_field = ", disbursement_date = CURRENT_TIMESTAMP"

    cursor.execute(
        f"UPDATE loans SET status = ?{update_field} WHERE loan_id = ?",
        (new_status, loan_id)
    )
    conn.commit()
    conn.close()


# User Management
def add_user(username, password, role, branch_id=None):
    """Adds a new user to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    hashed_pw = hash_password(password)
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role, branch_id) VALUES (?, ?, ?, ?)",
            (username, hashed_pw, role, branch_id)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        raise ValueError(f"User '{username}' already exists.")
    finally:
        conn.close()

def get_user(username):
    """Retrieves a user by their username."""
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return user

# Client Management
# TODO: Implement add_client, get_client, update_client

# Loan Management
# TODO: Implement apply_for_loan, approve_loan, disburse_loan

# Repayment Management
# TODO: Implement record_repayment

if __name__ == '__main__':
    print("Initializing database...")
    initialize_database()
    print("Database `loan_management.db` initialized successfully with the new schema.")
    # Example: Add a default admin user if one doesn't exist
    if not get_user('admin'):
        print("Adding default admin user...")
        add_user('admin', 'admin123', 'admin')
        print("Default admin user added with username 'admin' and password 'admin123'.")
