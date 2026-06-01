import streamlit as st
import pandas as pd

from auth import login
from db import connect_db
from schema import get_schema
from rag import find_relevant_table
from sql_engine import generate_sql
from memory import init_memory, add_message
from dashboard import show_dashboard, export_csv
from feedback import feedback

# LOGIN
if "user" not in st.session_state:
    login()
    st.stop()

st.title("🤖 AI Data Assistant")

# DB CONNECTION
host = st.text_input("Host", "localhost")
user = st.text_input("DB User")
password = st.text_input("DB Password", type="password")
db_name = st.text_input("Database")

if st.button("Connect"):
    conn = connect_db(host, user, password, db_name)
    st.session_state["conn"] = conn
    st.success("Connected")

# CHAT UI
init_memory()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

user_input = st.chat_input("Ask your data question...")

if user_input and "conn" in st.session_state:
    add_message("user", user_input)

    schema = get_schema(st.session_state["conn"])
    table = find_relevant_table(user_input, schema)
    sql = generate_sql(user_input, table)

    df = pd.read_sql(sql, st.session_state["conn"])

    response = f"Using table: {table}\n\nSQL: {sql}"
    
    add_message("assistant", response)

    with st.chat_message("assistant"):
        st.write(response)
        st.dataframe(df)

        show_dashboard(df)
        export_csv(df)
        feedback()