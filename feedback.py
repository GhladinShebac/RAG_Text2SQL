import streamlit as st

def feedback():
    fb = st.radio("Was this helpful?", ["Yes", "No"])
    if st.button("Submit Feedback"):
        st.success("Feedback saved")