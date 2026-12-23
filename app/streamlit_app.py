"""The website. Run:  streamlit run app/streamlit_app.py"""
import streamlit as st

st.set_page_config(page_title="Credit Decision Toolkit", page_icon="💳")
st.navigation([
    st.Page("home.py", title="Home", icon="🏠", default=True),
    st.Page("check_applicant.py", title="Check an applicant", icon="📝"),
], position="top").run()
