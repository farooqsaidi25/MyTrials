import streamlit as st
from database import initialize_database, get_user, check_password

# --- Page Configuration ---
st.set_page_config(
    page_title="Njira Loan Management",
    page_icon="🇲🇼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Database Initialization ---
initialize_database()

# --- Session State Management ---
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_role' not in st.session_state:
    st.session_state.user_role = None

# --- Login Form ---
def login_form():
    st.title("🔒 Njira Loan Management System")
    st.markdown("Please log in to continue.")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            user = get_user(username)
            if user and check_password(password, user['password_hash']):
                st.session_state.authenticated = True
                st.session_state.user_role = user['role']
                st.rerun()
            else:
                st.error("Invalid username or password.")

# --- Main Application ---
def main_app():
    st.sidebar.title(f"Welcome, {st.session_state.user_role}")
    st.sidebar.markdown("---")

    st.title("🇲🇼 Main Dashboard")
    st.markdown("An overview of the loan portfolio and key metrics.")

    # --- Placeholder KPIs ---
    st.header("Key Performance Indicators", divider="rainbow")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Clients", "0")
    col2.metric("Active Loans", "0")
    col3.metric("Outstanding Balance", "MWK 0.00")
    col4.metric("Portfolio at Risk (PAR)", "0%")

    st.markdown("---")
    st.info("Dashboard visualizations and detailed metrics will be implemented in a future update.")

    if st.sidebar.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.user_role = None
        st.rerun()

# --- App Router ---
if not st.session_state.authenticated:
    login_form()
else:
    main_app()
