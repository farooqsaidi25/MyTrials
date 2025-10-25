import streamlit as st
import pandas as pd
from database import get_all_transactions, RECEIPTS_DIR
import os

st.set_page_config(
    page_title="Transaction History | Njira Impact Petty Cash",
    page_icon="📜",
    layout="wide"
)

st.title("📜 Transaction History")
st.markdown("View, search, and sort all recorded petty cash transactions.")

# --- Data Loading ---
df = get_all_transactions()

# --- Search and Filter ---
st.sidebar.header("Filter & Search")
search_term = st.sidebar.text_input("Search Description", key="search_desc")
transaction_type = st.sidebar.multiselect(
    "Filter by Type",
    options=df['type'].unique(),
    default=df['type'].unique()
)

# Apply filters
filtered_df = df[
    (df['description'].str.contains(search_term, case=False, na=False)) &
    (df['type'].isin(transaction_type))
]

# --- Display Data ---
if filtered_df.empty:
    st.warning("No transactions found matching your criteria.")
else:
    # Function to create a link to the receipt
    def make_receipt_link(filename):
        if filename:
            path = os.path.join(RECEIPTS_DIR, filename)
            if os.path.exists(path):
                # This is a bit of a hack to serve local files. Streamlit doesn't support it directly.
                # A better approach for production would be a small web server for the receipts.
                return f"file:///{os.path.abspath(path)}"
        return None

    # We can't use st.column_config.LinkColumn for local files directly.
    # Instead, we show the filename and instruct user how to view it.
    st.info("To view a receipt, copy the filename and open it from the 'receipts' folder in the application directory.", icon="ℹ️")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
            "type": st.column_config.TextColumn("Type"),
            "description": st.column_config.TextColumn("Description", width="large"),
            "amount": st.column_config.NumberColumn("Amount", format="MWK %.2f"),
            "balance_after": st.column_config.NumberColumn("Balance After", format="MWK %.2f"),
            "receipt_filename": st.column_config.TextColumn("Receipt Filename"),
            "transaction_id": None, # Hide transaction_id
            "created_timestamp": None # Hide timestamp
        },
        column_order=("date", "type", "description", "amount", "balance_after", "receipt_filename")
    )

    # --- Data Export ---
    st.markdown("---")
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv,
        file_name='petty_cash_history.csv',
        mime='text/csv',
    )
