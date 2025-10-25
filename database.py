import sqlite3
import bcrypt
import os
from datetime import datetime

def get_db_connection():
    """Creates a connection to the SQLite database."""
    db_file = os.environ.get("DB_FILE", "petty_cash.db")
    conn = sqlite3.connect(db_file, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    """Initializes the database by creating tables."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('Employee', 'Admin', 'Finance'))
    )
    """)

    # Requests table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS requests (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        purpose TEXT NOT NULL,
        amount REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending', 'Approved', 'Rejected')),
        approved_by INTEGER,
        approval_date TIMESTAMP,
        remarks TEXT,
        FOREIGN KEY (user_id) REFERENCES users (user_id),
        FOREIGN KEY (approved_by) REFERENCES users (user_id)
    )
    """)

    # Expenses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id INTEGER NOT NULL,
        expense_date TIMESTAMP NOT NULL,
        description TEXT NOT NULL,
        amount REAL NOT NULL,
        receipt_path TEXT,
        FOREIGN KEY (request_id) REFERENCES requests (request_id)
    )
    """)

    # Audit trail table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_trail (
        audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        details TEXT,
        FOREIGN KEY (user_id) REFERENCES users (user_id)
    )
    """)

    conn.commit()
    conn.close()

def add_user(username, password, role):
    """Adds a new user with a hashed password."""
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (username, hashed_password.decode('utf-8'), role))
        conn.commit()
    except sqlite3.IntegrityError:
        return False  # Username already exists
    finally:
        conn.close()
    return True

def verify_user(username, password):
    """Verifies user credentials."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    if user and bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        return user
    return None

if __name__ == '__main__':
    initialize_database()
    # Example: Add a default admin user if one doesn't exist
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        add_user('admin', 'admin123', 'Admin')
        print("Default admin user created.")
    conn.close()
    print("Database initialized.")
