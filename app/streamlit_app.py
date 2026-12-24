"""Loan Rule Lab, the website. Run:  streamlit run app/streamlit_app.py"""
import streamlit as st

from layout import STYLE

st.set_page_config(page_title="Loan Rule Lab", page_icon=":material/balance:")
st.html(STYLE)

# There is no menu: buttons lead the way, so nobody sees the 2015 results before Step 3
st.navigation([
    st.Page("home.py", title="Loan Rule Lab", default=True),
    st.Page("check_applicant.py", title="Step 1: Meet three clients"),
    st.Page("make_rule.py", title="Step 2: Make a rule"),
    st.Page("results_2015.py", title="Step 3: Test the rule"),
    st.Page("about.py", title="About this project"),
], position="hidden").run()
