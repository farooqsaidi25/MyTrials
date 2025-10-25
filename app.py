import streamlit as st
from database import initialize_database

# --- Page Configuration ---
st.set_page_config(
    page_title="Petty Cash Acquisition System",
    page_icon="💵",
    layout="centered",
    initial_sidebar_state="auto",
)

# --- Database Initialization ---
initialize_database()

# --- Main App ---
def main_app():
    st.sidebar.title("Navigation")
    # Add navigation links here in the future

    st.title("Dashboard")
    st.write("Welcome to the Petty Cash Acquisition System.")
    # Placeholder for the main application content
    # We will build out the features here in subsequent steps.


# --- App Entrypoint ---
main_app()
