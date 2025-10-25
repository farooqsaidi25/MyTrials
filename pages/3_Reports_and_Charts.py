import streamlit as st
import plotly.express as px
from database import get_all_transactions
import pandas as pd

st.set_page_config(
    page_title="Reports & Charts | Njira Impact Petty Cash",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Reports & Charts")
st.markdown("Visualize your petty cash data to gain insights.")

# --- Data Loading ---
df = get_all_transactions()
df['date'] = pd.to_datetime(df['date'])

# --- Date Range Filter ---
st.sidebar.header("Date Filter")
min_date = df['date'].min().date()
max_date = df['date'].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_filter"
)

# Filter dataframe based on date range
start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
filtered_df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]

# --- Main Content ---
if filtered_df.empty:
    st.warning("No data available for the selected date range.")
else:
    # --- Chart 1: Transaction Type Distribution ---
    st.header("Transaction Breakdown", divider="rainbow")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("By Amount")
        type_summary_amount = filtered_df.groupby('type')['amount'].sum().reset_index()
        fig_pie_amount = px.pie(
            type_summary_amount,
            names='type',
            values='amount',
            title='Acquisitions vs. Expenses (by Value)',
            color='type',
            color_discrete_map={'acquisition': 'green', 'expense': 'red'}
        )
        st.plotly_chart(fig_pie_amount, use_container_width=True)

    with col2:
        st.subheader("By Count")
        type_summary_count = filtered_df['type'].value_counts().reset_index()
        type_summary_count.columns = ['type', 'count']
        fig_pie_count = px.pie(
            type_summary_count,
            names='type',
            values='count',
            title='Acquisitions vs. Expenses (by Count)',
            color='type',
            color_discrete_map={'acquisition': 'mediumseagreen', 'expense': 'lightcoral'}
        )
        st.plotly_chart(fig_pie_count, use_container_width=True)

    # --- Chart 2: Cumulative Balance Over Time ---
    st.markdown("---")
    st.header("Balance Trend", divider="rainbow")
    balance_trend_df = filtered_df.sort_values(by='date')
    fig_balance_line = px.line(
        balance_trend_df,
        x='date',
        y='balance_after',
        title='Petty Cash Balance Over Time',
        markers=True,
        labels={'date': 'Date', 'balance_after': 'Balance (MWK)'}
    )
    fig_balance_line.update_traces(line=dict(color='purple', width=3))
    st.plotly_chart(fig_balance_line, use_container_width=True)

    # --- Table: Summary Statistics ---
    st.markdown("---")
    st.header("Summary Statistics", divider="rainbow")

    total_acquisitions = filtered_df[filtered_df['type'] == 'acquisition']['amount'].sum()
    total_expenses = filtered_df[filtered_df['type'] == 'expense']['amount'].sum()
    net_flow = total_acquisitions - total_expenses

    stats_col1, stats_col2, stats_col3 = st.columns(3)
    stats_col1.metric("Total Acquisitions", f"MWK {total_acquisitions:,.2f}")
    stats_col2.metric("Total Expenses", f"MWK {total_expenses:,.2f}")
    stats_col3.metric("Net Cash Flow", f"MWK {net_flow:,.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    avg_acquisition = filtered_df[filtered_df['type'] == 'acquisition']['amount'].mean()
    avg_expense = filtered_df[filtered_df['type'] == 'expense']['amount'].mean()
    largest_expense = filtered_df[filtered_df['type'] == 'expense']['amount'].max()

    stats2_col1, stats2_col2, stats2_col3 = st.columns(3)
    stats2_col1.metric("Avg. Acquisition Size", f"MWK {avg_acquisition:,.2f}" if not pd.isna(avg_acquisition) else "N/A")
    stats2_col2.metric("Avg. Expense Size", f"MWK {avg_expense:,.2f}" if not pd.isna(avg_expense) else "N/A")
    stats2_col3.metric("Largest Single Expense", f"MWK {largest_expense:,.2f}" if not pd.isna(largest_expense) else "N/A")
