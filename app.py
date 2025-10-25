import streamlit as st
import plotly.graph_objects as go
from database import (
    initialize_database,
    get_dashboard_metrics,
    get_recent_transactions,
    get_balance_over_time,
    get_acquisitions_vs_expenses,
    format_currency,
)

# --- Page Configuration ---
st.set_page_config(
    page_title="Dashboard | Njira Impact Petty Cash",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Database Initialization ---
initialize_database()

# --- Data Loading ---
metrics = get_dashboard_metrics()
balance_over_time_df = get_balance_over_time()
recent_transactions_df = get_recent_transactions(limit=10)

# --- Styling ---
st.markdown("""
<style>
    /* Custom CSS for a cleaner look */
    .stMetric {
        border-radius: 10px;
        padding: 15px;
        background-color: #f0f2f6;
    }
    .stMetric[data-testid="stMetricValue"] > div {
        font-size: 2.5rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.title("Njira Impact Petty Cash")
    st.markdown("---")

    balance_color = "green" if metrics["current_balance"] >= 0 else "red"
    st.markdown(f'### Current Balance:')
    st.markdown(f'<h1 style="color:{balance_color};">{format_currency(metrics["current_balance"])}</h1>', unsafe_allow_html=True)

    st.markdown("---")
    st.info("Navigate to other pages to add transactions or view detailed reports.")
    st.markdown("Created for **Njira Impact**")

# --- Main Dashboard ---
st.title("🏠 Dashboard Overview")
st.markdown("A real-time summary of your petty cash status.")

# --- Metric Cards ---
st.header("Key Metrics", divider="rainbow")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="💰 Total Acquisitions",
        value=format_currency(metrics["total_acquisitions"])
    )
with col2:
    st.metric(
        label="支出 Total Expenses",
        value=format_currency(metrics["total_expenses"])
    )
with col3:
    st.metric(
        label="🔄 Total Transactions",
        value=str(metrics["transaction_count"])
    )

st.markdown("---")

# --- Charts ---
st.header("Visual Analytics", divider="rainbow")
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Balance Over Time")
    if not balance_over_time_df.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=balance_over_time_df['date'],
            y=balance_over_time_df['balance_after'],
            mode='lines+markers',
            name='Balance',
            line=dict(color='royalblue', width=3)
        ))
        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='Balance (MWK)',
            margin=dict(l=20, r=20, t=40, b=20),
            height=400,
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No transaction data available to display balance trend.")

with chart_col2:
    st.subheader("Acquisitions vs. Expenses")
    period = st.selectbox("Group by:", ["Monthly", "Weekly"], key="chart_period")

    av_df = get_acquisitions_vs_expenses(period=period.lower())

    if not av_df.empty:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=av_df['period'],
            y=av_df['acquisitions'],
            name='Acquisitions',
            marker_color='green'
        ))
        fig.add_trace(go.Bar(
            x=av_df['period'],
            y=av_df['expenses'],
            name='Expenses',
            marker_color='red'
        ))
        fig.update_layout(
            barmode='group',
            xaxis_title='Period',
            yaxis_title='Amount (MWK)',
            margin=dict(l=20, r=20, t=40, b=20),
            height=400,
            legend_title_text='Transaction Type'
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data available for acquisitions vs. expenses comparison.")

# --- Recent Transactions Table ---
st.markdown("---")
st.header("Recent Transactions", divider="rainbow")
if not recent_transactions_df.empty:
    st.dataframe(
        recent_transactions_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
            "type": st.column_config.TextColumn("Type"),
            "description": st.column_config.TextColumn("Description", width="large"),
            "amount": st.column_config.NumberColumn("Amount", format="%.2f"),
            "balance_after": st.column_config.NumberColumn("Balance After", format="%.2f"),
            "receipt_filename": st.column_config.TextColumn("Receipt"),
        },
        column_order=("date", "type", "description", "amount", "balance_after", "receipt_filename")
    )
else:
    st.success("No transactions recorded yet. Add an acquisition to get started!")
