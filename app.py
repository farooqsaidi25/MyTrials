import streamlit as st
import altair as alt
import pandas as pd
from database import (
    initialize_database,
    get_dashboard_metrics,
    get_sales_trend_data,
    get_top_selling_products,
    get_low_stock_products,
    get_monthly_expense_data,
    format_currency
)

# --- Page Configuration ---
st.set_page_config(
    page_title="Dashboard | Inventory & Sales Tracker",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Database Initialization ---
# Ensure the database and tables are created on first run
initialize_database()

# --- Main Dashboard ---
st.title("📊 Dashboard")
st.markdown("A clean overview of your business's key metrics.")

# --- Fetch Data ---
metrics = get_dashboard_metrics()
sales_trend_df = get_sales_trend_data(days=7)
top_products_df = get_top_selling_products(limit=5)
low_stock_df = get_low_stock_products()
expense_trend_df = get_monthly_expense_data()

# --- Metric Cards ---
st.header("Key Metrics", divider="rainbow")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="💰 Today's Sales",
        value=format_currency(metrics["today_sales"])
    )

with col2:
    st.metric(
        label="📦 Total Inventory Value",
        value=format_currency(metrics["inventory_value"]),
        help="Calculated based on the cost price of all items in stock."
    )

with col3:
    st.metric(
        label="📊 Total Products",
        value=str(metrics["total_products"])
    )

with col4:
    st.metric(
        label="⚠️ Low Stock Items",
        value=str(metrics["low_stock_count"]),
        delta_color="inverse"
    )

st.markdown("---")

# --- Charts ---
st.header("Visualizations", divider="rainbow")
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Sales Trend (Last 7 Days)")
    if not sales_trend_df.empty:
        sales_chart = alt.Chart(sales_trend_df).mark_line(
            point=True,
            strokeWidth=3
        ).encode(
            x=alt.X('day:T', title='Date'),
            y=alt.Y('total_sales:Q', title='Total Sales (MWK)'),
            tooltip=[
                alt.Tooltip('day:T', title='Date'),
                alt.Tooltip('total_sales:Q', title='Sales', format='MWK ,.2f')
            ]
        ).properties(
            height=300
        ).interactive()
        st.altair_chart(sales_chart, use_container_width=True)
    else:
        st.info("No sales data available for the last 7 days.")

with chart_col2:
    st.subheader("Top 5 Selling Products")
    if not top_products_df.empty:
        top_products_chart = alt.Chart(top_products_df).mark_bar(
            cornerRadius=5
        ).encode(
            x=alt.X('total_quantity_sold:Q', title='Quantity Sold'),
            y=alt.Y('name:N', title='Product', sort='-x'),
            tooltip=[
                alt.Tooltip('name:N', title='Product'),
                alt.Tooltip('total_quantity_sold:Q', title='Quantity Sold')
            ]
        ).properties(
            height=300
        )
        st.altair_chart(top_products_chart, use_container_width=True)
    else:
        st.info("No sales data available to determine top products.")

# --- Expense Chart ---
st.markdown("---")
st.header("Monthly Expenses", divider="rainbow")
if not expense_trend_df.empty:
    expense_chart = alt.Chart(expense_trend_df).mark_bar().encode(
        x=alt.X('month:T', title='Month'),
        y=alt.Y('total_expenses:Q', title='Total Expenses (MWK)'),
        tooltip=[
            alt.Tooltip('month:T', title='Month'),
            alt.Tooltip('total_expenses:Q', title='Expenses', format='MWK ,.2f')
        ]
    ).properties(
        height=300
    )
    st.altair_chart(expense_chart, use_container_width=True)
else:
    st.info("No expense data available for the current year.")

# --- Low Stock Alert ---
if not low_stock_df.empty:
    st.markdown("---")
    st.header("Low Stock Items", divider="rainbow")
    st.warning("The following items are at or below their reorder level. Consider restocking soon.")

    st.dataframe(
        low_stock_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "name": st.column_config.TextColumn("Product Name"),
            "quantity": st.column_config.NumberColumn("Current Quantity"),
            "reorder_level": st.column_config.NumberColumn("Reorder Level"),
        }
    )
else:
    st.success("All products are above their reorder levels.")