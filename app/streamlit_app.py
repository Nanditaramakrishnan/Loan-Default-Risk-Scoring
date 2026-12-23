"""The website. Run:  streamlit run app/streamlit_app.py"""
import streamlit as st

st.set_page_config(page_title="Credit Decision Toolkit", page_icon="💳")

# Less empty space, and a bigger main button and bigger numbers on the home page
st.html("""<style>
.stMainBlockContainer { padding-top: 5rem; padding-bottom: 2rem; }
.st-key-start button { padding: 0.75rem 1.75rem; }
.st-key-start button p { font-size: 1.15rem; font-weight: 600; }
.st-key-cards h2 { padding: 0; font-size: 2rem; }
</style>""")

st.navigation([
    st.Page("home.py", title="Home", icon=":material/home:", default=True),
    st.Page("check_applicant.py", title="Check an applicant", icon=":material/fact_check:"),
], position="top").run()
