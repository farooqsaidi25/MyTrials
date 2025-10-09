import streamlit as st
import pandas as pd
from database import (
    get_all_products,
    add_product,
    update_product,
    delete_product,
    format_currency
)

# --- Page Configuration ---
st.set_page_config(
    page_title="Inventory Management",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Inventory Management")
st.markdown("Add, edit, and delete your products from this central hub.")

# --- Helper Functions ---
def load_data():
    """Loads product data from the database."""
    return get_all_products()

def style_stock_levels(df):
    """Applies color coding to stock levels."""
    def color_code(row):
        quantity = row['quantity']
        reorder_level = row['reorder_level']
        if quantity <= 0:
            return ['background-color: #FFCDD2'] * len(row) # Red for out of stock
        elif quantity <= reorder_level:
            return ['background-color: #FFF9C4'] * len(row) # Yellow for low stock
        else:
            return [''] * len(row) # Default

    return df.style.apply(color_code, axis=1)

# --- Session State Initialization ---
if 'products_df' not in st.session_state:
    st.session_state.products_df = load_data()
if 'original_df' not in st.session_state:
    st.session_state.original_df = st.session_state.products_df.copy()

# --- Add Product Form ---
with st.expander("➕ Add a New Product", expanded=False):
    with st.form("new_product_form", clear_on_submit=True):
        st.subheader("Enter Product Details")

        # Two columns for a cleaner layout
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Product Name*", help="The official name of the product.")
            quantity = st.number_input("Initial Quantity*", min_value=0, step=1, help="How many units are currently in stock.")
            unit_price = st.number_input("Unit Price (MWK)*", min_value=0.0, format="%.2f", help="The selling price for one unit.")

        with col2:
            sku = st.text_input("SKU (Stock Keeping Unit)", help="A unique code for the product (optional).")
            category = st.text_input("Category", help="e.g., Electronics, Apparel, Food (optional).")
            cost_price = st.number_input("Cost Price (MWK)", min_value=0.0, format="%.2f", help="The cost to acquire one unit (optional).")
            reorder_level = st.number_input("Reorder Level", min_value=0, step=1, value=10, help="The stock level that triggers a low stock alert.")

        description = st.text_area("Description", help="A brief description of the product (optional).")

        submitted = st.form_submit_button("Save Product", type="primary")
        if submitted:
            if not name or quantity is None or unit_price is None:
                st.error("Please fill in all required fields: Name, Quantity, and Unit Price.")
            else:
                try:
                    add_product(name, quantity, unit_price, sku, category, description, cost_price, reorder_level)
                    st.success(f"✅ Product '{name}' added successfully!")
                    # Refresh data in session state
                    st.session_state.products_df = load_data()
                    st.session_state.original_df = st.session_state.products_df.copy()
                    st.rerun()
                except Exception as e:
                    st.error(f"Error adding product: {e}")

# --- Display and Edit Products ---
st.header("Product List", divider="rainbow")

if st.session_state.products_df.empty:
    st.info("No products found. Add a new product using the form above to get started.")
else:
    # Use st.data_editor for inline editing
    edited_df = st.data_editor(
        st.session_state.products_df,
        key="data_editor",
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "product_id": None, # Hide the ID column
            "name": st.column_config.TextColumn("Product Name", required=True),
            "quantity": st.column_config.NumberColumn("Quantity", min_value=0, required=True),
            "unit_price": st.column_config.NumberColumn("Unit Price (MWK)", format="MWK %.2f", required=True),
            "cost_price": st.column_config.NumberColumn("Cost Price (MWK)", format="MWK %.2f"),
            "reorder_level": st.column_config.NumberColumn("Reorder Level", min_value=0),
            "date_added": st.column_config.DateColumn("Date Added", disabled=True),
            "last_updated": st.column_config.DateColumn("Last Updated", disabled=True),
        }
    )

    # --- Save Changes Logic ---
    # This block detects changes and provides a button to save them.
    if not edited_df.equals(st.session_state.original_df):
        st.warning("You have unsaved changes. Click the button below to save them to the database.")

        if st.button("💾 Save All Changes", type="primary"):
            try:
                # Find updated rows
                diff = pd.concat([st.session_state.original_df, edited_df]).drop_duplicates(keep=False)
                for index, row in edited_df.iterrows():
                    if index < len(st.session_state.original_df) and not row.equals(st.session_state.original_df.loc[index]):
                        # It's an update
                        update_product(
                            product_id=row['product_id'], name=row['name'], sku=row['sku'],
                            category=row['category'], description=row['description'], quantity=row['quantity'],
                            unit_price=row['unit_price'], cost_price=row['cost_price'], reorder_level=row['reorder_level']
                        )

                # Find deleted rows
                deleted_ids = st.session_state.original_df[~st.session_state.original_df['product_id'].isin(edited_df['product_id'])]['product_id']
                for pid in deleted_ids:
                    delete_product(pid)

                st.success("✅ All changes saved successfully!")
                # Refresh data and rerun
                st.session_state.products_df = load_data()
                st.session_state.original_df = st.session_state.products_df.copy()
                st.rerun()

            except Exception as e:
                st.error(f"An error occurred while saving changes: {e}")

    # --- Export to CSV ---
    st.markdown("---")
    csv = st.session_state.products_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export to CSV",
        data=csv,
        file_name='inventory_export.csv',
        mime='text/csv',
    )