import streamlit as st
from datetime import datetime
from database import add_transaction

st.set_page_config(
    page_title="Add Transaction | Njira Impact Petty Cash",
    page_icon="📝",
    layout="centered"
)

st.title("📝 Add New Transaction")
st.markdown("Record a new cash acquisition or expense.")

# --- Transaction Form ---
with st.form("transaction_form", clear_on_submit=True):
    transaction_type = st.selectbox(
        "Transaction Type",
        ["Acquisition", "Expense"],
        index=1, # Default to Expense
        help="Select 'Acquisition' for adding money, 'Expense' for spending money."
    )

    col1, col2 = st.columns(2)
    with col1:
        date = st.date_input("Date", value=datetime.now())
    with col2:
        amount = st.number_input(
            "Amount (MWK)",
            min_value=0.01,
            step=100.0,
            format="%.2f"
        )

    description = st.text_input(
        "Description",
        placeholder="e.g., Office stationery purchase"
    )

    receipt = st.file_uploader(
        "Upload Receipt (Optional)",
        type=['png', 'jpg', 'jpeg', 'pdf']
    )

    submitted = st.form_submit_button("Record Transaction")

# --- Form Submission Logic ---
if submitted:
    if not description:
        st.error("Description is a required field.")
    elif not amount:
        st.error("Amount must be greater than zero.")
    else:
        try:
            receipt_info = None
            if receipt:
                receipt_info = {"name": receipt.name, "bytes": receipt.getvalue()}

            add_transaction(
                date=date,
                type=transaction_type.lower(),
                description=description,
                amount=amount,
                receipt_info=receipt_info
            )
            st.success(f"{transaction_type} of MWK {amount:,.2f} recorded successfully!")
            st.balloons()

        except ValueError as e:
            st.error(f"Error: {e}")
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")
