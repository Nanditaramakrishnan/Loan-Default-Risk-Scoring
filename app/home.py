"""Page 1: what the project is, and what it found. The numbers are from reports/final_test.md."""
import streamlit as st

DASHBOARD = ("https://public.tableau.com/app/profile/nandita.ramakrishnan/viz/"
             "Loanapprovaldashboard_17979994470270/Loanapprovaldashboard")
GITHUB = "https://github.com/Nanditaramakrishnan/Loan-Default-Risk-Scoring"

st.title("Which loans should a lender approve?")
st.write(
    "Some people who borrow money do not pay it all back, so a lender has to choose who gets a loan. "
    "This project used real past loans from a company called Lending Club to give each borrower a score, "
    "where more points means safer. "
    "It then tested one simple rule on loans from a later year: approve everyone with 570 points or more."
)
st.page_link("check_applicant.py", label="**Try it: check an applicant**", icon="📝")

st.header("The main result")
with st.container(border=True):
    st.metric("Extra profit from the 570-point rule", "$7.97M")
    st.write("This compares the rule with approving everyone, on 36-month loans from 2015. "
             "It is an estimate, and it assumes that money costs the lender 5% a year.")

st.header("What did not work")
st.markdown("""
- **Total profit almost vanished.** The rule made \\$49.85M on 2014 loans, but only \\$7.03M on 2015 loans.
- **It did not beat Lending Club's own grades in the 2015 test.** The two made about the same profit.
- **It guessed the risk too low.** It expected 13.33% of the 2015 loans to go bad, and 14.88% did.
- **It sent too many files to people.** Close cases go to a reviewer. That meant 67.8 files a day, for a team
  assumed to handle 50.
""")

st.header("See more")
left, right = st.columns(2)
left.link_button("Open the live dashboard", DASHBOARD, type="primary", width="stretch")
right.link_button("See the code on GitHub", GITHUB, width="stretch")

st.caption("The data only covers people Lending Club had already approved. Fairness has not been tested.")
