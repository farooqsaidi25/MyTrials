import streamlit as st
import pandas as pd
from database import (
    get_all_products,
    record_sale,
    get_sales_history,
    get_sale_details,
    format_currency
)

# --- Page Configuration ---
st.set_page_config(
    page_title="Sales Tracking",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Sales Tracking")
st.markdown("Record new sales transactions and view historical data.")

# --- Session State Initialization ---
def init_session_state():
    """Initializes session state variables for the sales page."""
    if 'cart' not in st.session_state:
        st.session_state.cart = []
    if 'products' not in st.session_state:
        st.session_state.products = get_all_products()

init_session_state()

# --- Helper Functions ---
def calculate_totals():
    """Calculates the subtotal and total amount for the items in the cart."""
    subtotal = sum(item['subtotal'] for item in st.session_state.cart)
    # In a real-world app, you might add taxes or discounts here.
    total = subtotal
    return subtotal, total

def reset_cart():
    """Clears the shopping cart."""
    st.session_state.cart = []

# --- New Sale Section ---
st.header("Record a New Sale", divider="rainbow")

# Two main columns for the sale interface
col_add_item, col_cart_summary = st.columns([2, 3])

with col_add_item:
    st.subheader("Add Products to Sale")

    # Form to add an item to the cart
    with st.form("add_item_form", clear_on_submit=True):
        products_df = st.session_state.products

        # Autocomplete for product selection
        product_list = products_df['name'].tolist()
        selected_product_name = st.selectbox(
            "Search for a product",
            options=product_list,
            index=None,
            placeholder="Start typing to search...",
            help="Click in the box and start typing a product name to search from the list."
        )

        quantity_to_sell = st.number_input("Quantity", min_value=1, step=1, value=1)

        add_to_cart_submitted = st.form_submit_button("Add to Cart")

        if add_to_cart_submitted and selected_product_name:
            product_details = products_df[products_df['name'] == selected_product_name].iloc[0]

            # Check if there's enough stock
            if quantity_to_sell > product_details['quantity']:
                st.error(f"Not enough stock for '{selected_product_name}'. Only {product_details['quantity']} available.")
            else:
                cart_item = {
                    "product_id": int(product_details['product_id']),
                    "name": selected_product_name,
                    "quantity": quantity_to_sell,
                    "unit_price": float(product_details['unit_price']),
                    "subtotal": quantity_to_sell * float(product_details['unit_price'])
                }
                st.session_state.cart.append(cart_item)
                st.rerun()

with col_cart_summary:
    st.subheader("Current Sale")

    if not st.session_state.cart:
        st.info("The cart is empty. Add products using the form on the left.")
    else:
        # Display cart items in a DataFrame
        cart_df = pd.DataFrame(st.session_state.cart)
        # Format currency columns for display
        cart_df['unit_price'] = cart_df['unit_price'].apply(lambda x: f"{x:,.2f}")
        cart_df['subtotal'] = cart_df['subtotal'].apply(lambda x: f"{x:,.2f}")

        st.dataframe(
            cart_df[['name', 'quantity', 'unit_price', 'subtotal']],
            hide_index=True,
            use_container_width=True,
            column_config={
                "name": "Product",
                "quantity": "Qty",
                "unit_price": st.column_config.TextColumn("Unit Price (MWK)"),
                "subtotal": st.column_config.TextColumn("Subtotal (MWK)"),
            }
        )

        # Display totals
        subtotal, total_amount = calculate_totals()
        st.metric(label="Total Amount Due", value=format_currency(total_amount))

        # --- Complete Sale Form ---
        with st.form("complete_sale_form"):
            st.markdown("---")
            st.subheader("Finalize Sale")

            payment_method = st.selectbox(
                "Payment Method*",
                options=["Cash", "Mobile Money", "Bank Transfer", "Card"],
                index=0
            )
            customer_name = st.text_input("Customer Name (Optional)")
            notes = st.text_area("Notes (Optional)")

            # Form submission buttons
            form_col1, form_col2 = st.columns([1,1])
            with form_col1:
                complete_sale_submitted = st.form_submit_button("✅ Complete Sale", type="primary", use_container_width=True)
            with form_col2:
                if st.form_submit_button("❌ Cancel Sale", use_container_width=True):
                    reset_cart()
                    st.rerun()

            if complete_sale_submitted:
                if not st.session_state.cart:
                    st.error("Cannot complete sale with an empty cart.")
                else:
                    try:
                        record_sale(
                            cart=st.session_state.cart,
                            total_amount=total_amount,
                            payment_method=payment_method,
                            customer_name=customer_name,
                            notes=notes
                        )
                        st.success("🎉 Sale recorded successfully!")
                        # Clear cart and refresh product list
                        reset_cart()
                        st.session_state.products = get_all_products()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error recording sale: {e}")

# --- Sales History Section ---
st.markdown("---")
st.header("Sales History", divider="rainbow")

history_df = get_sales_history()

if history_df.empty:
    st.info("No sales have been recorded yet.")
else:
    # Date filter for sales history
    with st.expander("Filter by Date"):
        start_date = st.date_input("Start Date", None)
        end_date = st.date_input("End Date", None)

    if start_date and end_date:
        filtered_df = get_sales_history(start_date=start_date, end_date=end_date)
    else:
        filtered_df = history_df

    # Format currency for display
    display_df = filtered_df.copy()
    display_df['total_amount'] = display_df['total_amount'].apply(lambda x: f"{x:,.2f}")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "sale_id": "Sale ID",
            "sale_date": st.column_config.DatetimeColumn("Date & Time", format="YYYY-MM-DD hh:mm A"),
            "customer_name": "Customer",
            "total_amount": st.column_config.TextColumn("Total (MWK)"),
            "payment_method": "Payment Method",
            "notes": "Notes",
        }
    )

    # View details of a selected sale
    selected_sale_id = st.selectbox(
        "Select a Sale ID to view details",
        options=filtered_df['sale_id'].tolist(),
        index=None,
        placeholder="Select a Sale ID"
    )
    if selected_sale_id:
        details_df = get_sale_details(selected_sale_id)
        st.subheader(f"Details for Sale ID: {selected_sale_id}")

        # Format currency for display
        display_details_df = details_df.copy()
        display_details_df['unit_price'] = display_details_df['unit_price'].apply(lambda x: f"{x:,.2f}")
        display_details_df['subtotal'] = display_details_df['subtotal'].apply(lambda x: f"{x:,.2f}")

        st.dataframe(
            display_details_df[['name', 'quantity', 'unit_price', 'subtotal']],
            hide_index=True,
            use_container_width=True,
            column_config={
                "name": "Product",
                "quantity": "Qty",
                "unit_price": st.column_config.TextColumn("Price per Unit (MWK)"),
                "subtotal": st.column_config.TextColumn("Subtotal (MWK)"),
            }
        )