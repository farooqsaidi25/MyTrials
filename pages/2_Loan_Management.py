import streamlit as st
import pandas as pd
from database import get_all_clients, get_all_loan_products, apply_for_loan, get_loans_by_status, update_loan_status

st.set_page_config(page_title="Loan Management", layout="wide")

st.title("💰 Loan Management")
st.markdown("Manage loan applications, approvals, and disbursements.")

# --- Loan Application Form ---
st.header("New Loan Application", divider="rainbow")

clients = get_all_clients()
products = get_all_loan_products()

if clients.empty or products.empty:
    st.warning("Please ensure at least one client and one loan product exist before applying for a loan.")
else:
    with st.form("new_loan_form", clear_on_submit=True):
        client_id = st.selectbox(
            "Select Client",
            options=clients['client_id'],
            format_func=lambda x: f"{clients.loc[clients['client_id'] == x, 'first_name'].iloc[0]} {clients.loc[clients['client_id'] == x, 'last_name'].iloc[0]} (ID: {x})"
        )
        product_id = st.selectbox(
            "Select Loan Product",
            options=products['product_id'],
            format_func=lambda x: f"{products.loc[products['product_id'] == x, 'name'].iloc[0]}"
        )
        amount = st.number_input("Loan Amount", min_value=0.0, format="%.2f")

        submitted = st.form_submit_button("Submit Application")
        if submitted:
            try:
                apply_for_loan(int(client_id), int(product_id), amount)
                st.success("Loan application submitted successfully!")
            except Exception as e:
                st.error(f"Error submitting application: {e}")

# --- Loan Approval Queue ---
st.header("Pending Approval", divider="rainbow")
pending_loans = get_loans_by_status('pending')

if not pending_loans.empty:
    for index, loan in pending_loans.iterrows():
        with st.expander(f"Loan ID: {loan['loan_id']} - {loan['first_name']} {loan['last_name']} ({loan['product_name']}) - Amount: {loan['amount']:.2f}"):
            st.write(f"**Client:** {loan['first_name']} {loan['last_name']}")
            st.write(f"**Product:** {loan['product_name']}")
            st.write(f"**Amount:** {loan['amount']:.2f}")
            st.write(f"**Application Date:** {pd.to_datetime(loan['application_date']).strftime('%Y-%m-%d')}")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Approve", key=f"approve_{loan['loan_id']}", use_container_width=True):
                    update_loan_status(int(loan['loan_id']), 'approved')
                    st.success(f"Loan {loan['loan_id']} approved.")
                    st.rerun()
            with col2:
                if st.button("Reject", key=f"reject_{loan['loan_id']}", use_container_width=True):
                    update_loan_status(int(loan['loan_id']), 'rejected')
                    st.warning(f"Loan {loan['loan_id']} rejected.")
                    st.rerun()
else:
    st.info("No loans are currently pending approval.")
