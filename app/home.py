"""The first page: one question, one made-up person, two buttons."""
import streamlit as st

from clients import CLIENTS, SAYS, four_facts, open_client, yes_or_no
from layout import NOT_PAID, PAID, main_button, people
from rules import PRACTICE, results
from scorecard import best_points, decide, score

FACTS = {  # how to say the fact that lost the most points
    "fico_range_low": "the credit score", "annual_inc": "the income", "dti": "the debt payments",
    "inq_last_6mths": "recent credit checks", "loan_to_income": "the loan size", "purpose": "the loan reason",
    "home_ownership": "the housing situation", "emp_years": "the time in the job", "total_acc": "few credit accounts",
}

everyone = results(PRACTICE)
one_in = round(1 / everyone["bad_share"])
st.caption("Loan Rule Lab")
st.title(f"1 in {one_in} people won't pay their loan back in full. Would you lend to this person?", anchor=False)
people([(one_in - 1, PAID), (1, NOT_PAID)], one_in, f"{one_in} people. 1 of them has a different color.", width="240px")

with st.container(border=True):
    st.caption("Made-up example")
    four_facts(CLIENTS[0])
    said = st.session_state.get("answers", {}).get(1)
    if not said:
        yes_or_no(1)
    else:
        total, points = score(CLIENTS[0])
        worst = max(points, key=lambda name: best_points(name) - points[name])
        st.markdown(f"You said {said}. **The score says: {SAYS[decide(total)]}.**  \n"
                    f"One reason: {FACTS[worst]} lost the most points.")
        if main_button("See why"):
            open_client(1)
            st.switch_page("check_applicant.py")

st.caption(f"Based on {everyone['people']:,} real 2014 loans that Lending Club had already approved.")
st.caption("**1.** Meet three clients  →  **2.** Make a rule  →  **3.** Test the rule")
st.caption("Built by Nandita Ramakrishnan. 36-month loans only.")
