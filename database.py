import sqlite3
import pandas as pd
import os
from datetime import datetime

# --- Constants ---
DB_FILE = os.environ.get("DB_FILE", "data/petty_cash.db")
RECEIPTS_DIR = "receipts"

# --- Utility Functions ---
def get_db_connection():
    """Establishes a connection to the SQLite database, creating directories if necessary."""
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def format_currency(amount, currency="MWK"):
    """Formats a numeric value into a currency string."""
    if amount is None:
        return f"{currency} 0.00"
    return f"{currency} {amount:,.2f}"

# --- Database Initialization ---
def initialize_database():
    """Initializes the database schema, creating tables and the receipts directory."""
    os.makedirs(RECEIPTS_DIR, exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create transactions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE NOT NULL,
        type TEXT NOT NULL CHECK(type IN ('acquisition', 'expense')),
        description TEXT NOT NULL,
        amount REAL NOT NULL,
        balance_after REAL NOT NULL,
        receipt_filename TEXT,
        created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Create indexes for performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_date ON transactions(date);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_type ON transactions(type);")

    conn.commit()
    conn.close()

# --- Transaction Management ---
def get_current_balance():
    """Calculates the current petty cash balance from the last transaction."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT balance_after FROM transactions ORDER BY transaction_id DESC LIMIT 1")
    result = cursor.fetchone()
    conn.close()
    return result['balance_after'] if result else 0.0

def add_transaction(date, type, description, amount, receipt_info=None):
    """
    Records a new transaction (acquisition or expense) and updates the balance.
    Handles receipt file saving.
    """
    if amount <= 0:
        raise ValueError("Transaction amount must be positive.")

    current_balance = get_current_balance()

    if type == 'acquisition':
        new_balance = current_balance + amount
    elif type == 'expense':
        if amount > current_balance:
            raise ValueError("Expense exceeds the current balance.")
        new_balance = current_balance - amount
    else:
        raise ValueError("Invalid transaction type.")

    receipt_filename = None
    if receipt_info:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Sanitize filename just in case
        safe_filename = "".join(c for c in receipt_info['name'] if c.isalnum() or c in ('.', '_')).rstrip()
        receipt_filename = f"receipt_{timestamp}_{safe_filename}"

        # Save the file
        save_path = os.path.join(RECEIPTS_DIR, receipt_filename)
        with open(save_path, "wb") as f:
            f.write(receipt_info['bytes'])

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO transactions (date, type, description, amount, balance_after, receipt_filename)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (date, type, description, amount, new_balance, receipt_filename))
    conn.commit()
    conn.close()

def get_all_transactions(sort_by='date', ascending=False):
    """Retrieves all transactions as a pandas DataFrame."""
    conn = get_db_connection()
    query = f"SELECT * FROM transactions ORDER BY {sort_by} {'ASC' if ascending else 'DESC'}"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# --- Dashboard & Analytics ---
def get_dashboard_metrics():
    """Fetches key metrics for the main dashboard."""
    conn = get_db_connection()

    balance = get_current_balance()

    total_acquisitions = conn.execute("SELECT SUM(amount) FROM transactions WHERE type = 'acquisition'").fetchone()[0] or 0.0
    total_expenses = conn.execute("SELECT SUM(amount) FROM transactions WHERE type = 'expense'").fetchone()[0] or 0.0
    transaction_count = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] or 0

    conn.close()

    return {
        "current_balance": balance,
        "total_acquisitions": total_acquisitions,
        "total_expenses": total_expenses,
        "transaction_count": transaction_count
    }

def get_recent_transactions(limit=5):
    """Retrieves the most recent transactions."""
    return get_all_transactions(sort_by='transaction_id', ascending=False).head(limit)

def get_balance_over_time():
    """Fetches data to plot the balance over time."""
    df = get_all_transactions(sort_by='date', ascending=True)
    df['date'] = pd.to_datetime(df['date'])
    return df[['date', 'balance_after']]

def get_acquisitions_vs_expenses(period='monthly'):
    """
    Aggregates total acquisitions and expenses by a specified period (monthly or weekly).
    """
    df = get_all_transactions()
    if df.empty:
        return pd.DataFrame(columns=['period', 'acquisitions', 'expenses'])

    df['date'] = pd.to_datetime(df['date'])

    if period == 'monthly':
        df['period'] = df['date'].dt.to_period('M').astype(str)
    elif period == 'weekly':
        df['period'] = df['date'].dt.to_period('W').astype(str)
    else:
        raise ValueError("Invalid period specified. Use 'monthly' or 'weekly'.")

    summary = df.groupby(['period', 'type'])['amount'].sum().unstack(fill_value=0)
    summary = summary.rename(columns={'acquisition': 'acquisitions', 'expense': 'expenses'})

    # Ensure both columns exist
    if 'acquisitions' not in summary:
        summary['acquisitions'] = 0
    if 'expenses' not in summary:
        summary['expenses'] = 0

    return summary.reset_index()

if __name__ == '__main__':
    print("Initializing the Njira Impact Petty Cash database...")
    initialize_database()
    print("Database initialized successfully.")

    # Example usage (for testing)
    try:
        if get_current_balance() == 0.0:
            print("Adding initial acquisition...")
            add_transaction(datetime.now().date(), 'acquisition', 'Initial petty cash fund', 50000.00)
            print("First transaction added.")

        metrics = get_dashboard_metrics()
        print("\n--- Dashboard Metrics ---")
        for key, value in metrics.items():
            if 'balance' in key or 'acquisitions' in key or 'expenses' in key:
                print(f"{key.replace('_', ' ').title()}: {format_currency(value)}")
            else:
                print(f"{key.replace('_', ' ').title()}: {value}")

        print("\n--- Recent Transactions ---")
        recent_df = get_recent_transactions()
        print(recent_df)

    except Exception as e:
        print(f"An error occurred: {e}")
