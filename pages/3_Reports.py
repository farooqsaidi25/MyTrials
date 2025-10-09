import streamlit as st
import pandas as pd
from datetime import datetime
from database import (
    get_sales_history,
    get_all_products,
    get_low_stock_products,
    format_currency,
    get_db_connection
)

# --- Page Configuration ---
st.set_page_config(
    page_title="Reports",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Reports")
st.markdown("Generate and export detailed business reports.")

# --- Helper Function ---
def to_csv(df):
    """Converts a DataFrame to a CSV string for downloading."""
    return df.to_csv(index=False).encode('utf-8')

# --- Report Tabs ---
tab1, tab2, tab3 = st.tabs(["Sales Report", "Inventory Valuation", "Low Stock Report"])

# --- Sales Report Tab ---
with tab1:
    st.header("Sales Summary Report")
    st.markdown("Analyze sales performance within a specific date range.")

    # Date range filter
    today = datetime.today()
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", today.replace(day=1))
    with col2:
        end_date = st.date_input("End Date", today)

    if start_date and end_date and start_date <= end_date:
        # Fetch data for the selected range
        sales_df = get_sales_history(start_date=start_date, end_date=end_date)

        if sales_df.empty:
            st.info("No sales recorded in the selected period.")
        else:
            # --- Key Metrics ---
            total_sales = sales_df['total_amount'].sum()
            num_transactions = len(sales_df)

            # To get total items sold, we need to query the sale_items table
            conn = get_db_connection()
            sale_ids = tuple(sales_df['sale_id'].tolist())
            items_sold_query = f"SELECT SUM(quantity) FROM sale_items WHERE sale_id IN {sale_ids}"
            total_items_sold = conn.execute(items_sold_query).fetchone()[0] or 0
            conn.close()

            st.subheader("Summary Metrics")
            metric_col1, metric_col2, metric_col3 = st.columns(3)
            metric_col1.metric("Total Sales", format_currency(total_sales))
            metric_col2.metric("Number of Transactions", f"{num_transactions:,}")
            metric_col3.metric("Total Items Sold", f"{total_items_sold:,}")

            st.markdown("---")

            # --- Payment Method Breakdown ---
            st.subheader("Payment Methods")
            payment_breakdown = sales_df['payment_method'].value_counts().reset_index()
            payment_breakdown.columns = ['Payment Method', 'Number of Transactions']
            st.bar_chart(payment_breakdown, x='Payment Method', y='Number of Transactions')

            st.markdown("---")

            # --- Raw Data and Export ---
            st.subheader("Detailed Sales Data")
            st.dataframe(sales_df, use_container_width=True, hide_index=True)
            st.download_button(
                label="📥 Export Sales Report to CSV",
                data=to_csv(sales_df),
                file_name=f"sales_report_{start_date}_to_{end_date}.csv",
                mime='text/csv',
            )
    else:
        st.error("Please ensure the start date is before or the same as the end date.")

# --- Inventory Valuation Tab ---
with tab2:
    st.header("Inventory Valuation Report")
    st.markdown("View the total value of your current stock based on cost price.")

    products_df = get_all_products()

    if products_df.empty:
        st.info("No products in inventory.")
    else:
        # Calculate valuation for each product
        products_df['valuation'] = products_df['quantity'] * products_df['cost_price'].fillna(0)
        total_valuation = products_df['valuation'].sum()

        st.metric("Total Inventory Value", format_currency(total_valuation))

        st.markdown("---")

        # Display detailed table
        st.subheader("Inventory Details")
        st.dataframe(
            products_df[['name', 'quantity', 'cost_price', 'valuation']],
            use_container_width=True,
            hide_index=True,
            column_config={
                "name": "Product Name",
                "quantity": "Current Quantity",
                "cost_price": st.column_config.NumberColumn("Cost Price (MWK)", format="%.2f"),
                "valuation": st.column_config.NumberColumn("Valuation (MWK)", format="%.2f"),
            }
        )

        # Export button
        st.download_button(
            label="📥 Export Valuation Report to CSV",
            data=to_csv(products_df[['name', 'sku', 'category', 'quantity', 'cost_price', 'valuation']]),
            file_name='inventory_valuation_report.csv',
            mime='text/csv',
        )

# --- Low Stock Report Tab ---
with tab3:
    st.header("Low Stock Report")
    st.markdown("Find all products that are at or below their reorder level.")

    low_stock_df = get_low_stock_products()

    if low_stock_df.empty:
        st.success("✅ All products are currently above their reorder levels.")
    else:
        st.warning(f"You have {len(low_stock_df)} products that need restocking.")

        st.dataframe(
            low_stock_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "name": "Product Name",
                "quantity": "Current Quantity",
                "reorder_level": "Reorder Level",
            }
        )

        # Export button
        st.download_button(
            label="📥 Export Low Stock Report to CSV",
            data=to_csv(low_stock_df),
            file_name='low_stock_report.csv',
            mime='text/csv',
        )