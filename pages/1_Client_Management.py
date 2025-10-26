import streamlit as st
import pandas as pd
from database import add_client, get_all_clients

st.set_page_config(page_title="Client Management", layout="wide")

st.title("👥 Client Management")
st.markdown("Register new clients and view existing client information.")

# --- Client Registration Form ---
st.header("Register New Client", divider="rainbow")
with st.form("new_client_form", clear_on_submit=True):
    first_name = st.text_input("First Name", key="first_name")
    last_name = st.text_input("Last Name", key="last_name")
    national_id = st.text_input("National ID", key="national_id")
    phone_number = st.text_input("Phone Number", key="phone_number")
    address = st.text_area("Address", key="address")

    submitted = st.form_submit_button("Register Client")
    if submitted:
        if not all([first_name, last_name, national_id, phone_number]):
            st.warning("Please fill in all required fields.")
        else:
            try:
                add_client(national_id, first_name, last_name, phone_number, address)
                st.success(f"Client '{first_name} {last_name}' registered successfully!")
            except ValueError as e:
                st.error(e)
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

# --- Display Existing Clients ---
st.header("Existing Clients", divider="rainbow")
try:
    clients_df = get_all_clients()
    if not clients_df.empty:
        st.dataframe(
            clients_df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "client_id": "Client ID",
                "national_id": "National ID",
                "first_name": "First Name",
                "last_name": "Last Name",
                "phone_number": "Phone Number",
                "registration_date": "Registration Date"
            }
        )
    else:
        st.info("No clients have been registered yet.")
except Exception as e:
    st.error(f"Failed to load clients: {e}")
