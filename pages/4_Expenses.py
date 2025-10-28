import streamlit as st
import pandas as pd
from database import add_expense, get_all_expenses, delete_expense, format_currency
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="Expense Management",
    page_icon="💸",
    layout="wide"
)

st.title("💸 Expense Management")
st.markdown("Track and manage your business expenses.")

# --- Helper Functions ---
def load_data():
    """Loads expense data from the database."""
    return get_all_expenses()

# --- Session State Initialization ---
if 'expenses_df' not in st.session_state:
    st.session_state.expenses_df = load_data()

# --- Add Expense Form ---
with st.expander("💸 Add a New Expense", expanded=True):
    with st.form("new_expense_form", clear_on_submit=True):
        st.subheader("Enter Expense Details")

        col1, col2, col3 = st.columns(3)
        with col1:
            expense_date = st.date_input("Expense Date*", datetime.now())
        with col2:
            category = st.text_input("Category*", help="e.g., Rent, Utilities, Supplies")
        with col3:
            amount = st.number_input("Amount (MWK)*", min_value=0.0, format="%.2f")

        description = st.text_area("Description", help="A brief description of the expense (optional).")

        submitted = st.form_submit_button("Save Expense", type="primary")
        if submitted:
            if not category or amount is None or expense_date is None:
                st.error("Please fill in all required fields: Expense Date, Category, and Amount.")
            else:
                try:
                    add_expense(category, amount, description, expense_date)
                    st.success(f"✅ Expense of {format_currency(amount)} for '{category}' added successfully!")
                    st.session_state.expenses_df = load_data()
                    st.rerun()
                except Exception as e:
                    st.error(f"Error adding expense: {e}")

# --- Display Expenses ---
st.header("Expense List", divider="rainbow")

if st.session_state.expenses_df.empty:
    st.info("No expenses found. Add a new expense using the form above.")
else:
    # --- Delete Expense ---
    expense_to_delete = st.selectbox(
        "Select an expense to delete",
        options=st.session_state.expenses_df['expense_id'],
        format_func=lambda x: f"ID: {x} - {st.session_state.expenses_df[st.session_state.expenses_df['expense_id'] == x]['category'].values[0]} - {format_currency(st.session_state.expenses_df[st.session_state.expenses_df['expense_id'] == x]['amount'].values[0])}",
        index=None,
        placeholder="Select an expense to delete..."
    )

    if expense_to_delete:
        if st.button(f"Delete Expense ID: {expense_to_delete}", type="primary"):
            try:
                delete_expense(expense_to_delete)
                st.success(f"✅ Expense ID {expense_to_delete} deleted successfully!")
                st.session_state.expenses_df = load_data()
                st.rerun()
            except Exception as e:
                st.error(f"Error deleting expense: {e}")

    # --- Display Table ---
    display_df = st.session_state.expenses_df.copy()
    display_df['amount'] = display_df['amount'].apply(format_currency)
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "expense_id": "Expense ID",
            "expense_date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
            "category": "Category",
            "description": "Description",
            "amount": st.column_config.TextColumn("Amount (MWK)"),
        }
    )
