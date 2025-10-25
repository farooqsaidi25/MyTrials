import streamlit as st
from database import initialize_database, verify_user

# --- Page Configuration ---
st.set_page_config(
    page_title="Petty Cash Acquisition System",
    page_icon="💵",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- Database Initialization ---
initialize_database()

# --- Session State ---
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user' not in st.session_state:
    st.session_state.user = None

# --- Login Form ---
def login_form():
    st.title("💵 Petty Cash System")
    st.header("Login")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

        if submitted:
            user = verify_user(username, password)
            if user:
                st.session_state.authenticated = True
                st.session_state.user = dict(user)
                st.rerun()
            else:
                st.error("Invalid username or password")

# --- Main App ---
def main_app():
    st.sidebar.title(f"Welcome, {st.session_state.user['username']}")
    st.sidebar.write(f"Role: **{st.session_state.user['role']}**")
    if st.sidebar.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.user = None
        st.rerun()

    st.title("Dashboard")
    st.write("Welcome to the Petty Cash Acquisition System.")
    # Placeholder for the main application content
    # We will build out the features here in subsequent steps.


# --- App Entrypoint ---
if not st.session_state.authenticated:
    login_form()
else:
    main_app()
