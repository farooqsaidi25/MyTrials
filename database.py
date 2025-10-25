import sqlite3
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

    # Requests table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS requests (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        requester_name TEXT NOT NULL,
        request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        purpose TEXT NOT NULL,
        amount REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending', 'Approved', 'Rejected')),
        approval_date TIMESTAMP,
        remarks TEXT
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
        action TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        details TEXT
    )
    """)

    conn.commit()
    conn.close()


if __name__ == '__main__':
    initialize_database()
    print("Database initialized.")
