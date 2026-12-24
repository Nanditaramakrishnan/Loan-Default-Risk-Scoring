"""The first page: one question, one made-up person, two buttons."""
import streamlit as st

from layout import main_button, numbers
from rules import PRACTICE, results
from scorecard import CARD, best_points, decide, score

CLIENT = CARD["made_up_applicants"]["Applicant B"]  # the "Close case"
SAYS = {"Approve": "yes", "Review": "too close to call", "Decline": "no"}
FACTS = {  # how to say the fact that lost the most points
    "fico_range_low": "the credit score", "annual_inc": "the income", "dti": "the debt payments",
    "inq_last_6mths": "recent credit checks", "loan_to_income": "the loan size", "purpose": "the loan reason",
    "home_ownership": "the housing situation", "emp_years": "the time in the job", "total_acc": "few credit accounts",
}


def answer(word):
    st.session_state["answer"] = word


everyone = results(PRACTICE)
st.caption("Loan Rule Lab")
st.title(f"{everyone['people']:,} people want a loan. About 1 in {1 / everyone['bad_share']:.0f} won't pay it all "
         "back. Who would you say yes to?", anchor=False)

with st.container(border=True):
    st.caption("Made-up example")
    numbers([(f"${CLIENT['annual_inc']:,}", "income a year"), (f"${CLIENT['loan_amnt']:,}", "loan wanted"),
             (f"{CLIENT['fico_range_low']}", "credit score"), (f"{CLIENT['dti']}%", "of income goes to debts")])

    if "answer" not in st.session_state:
        yes, no = st.columns(2)
        yes.button("Say yes", type="primary", width="stretch", key="yes", on_click=answer, args=["yes"])
        no.button("Say no", type="primary", width="stretch", key="no", on_click=answer, args=["no"])
    else:
        total, points = score(CLIENT)
        worst = max(points, key=lambda name: best_points(name) - points[name])
        st.markdown(f"You said {st.session_state['answer']}. **The score says: {SAYS[decide(total)]}.**  \n"
                    f"One reason: {FACTS[worst]} lost the most points.")
        if main_button("See why"):
            st.session_state["client"] = CLIENT  # Step 1 opens with this person
            del st.session_state["answer"]
            st.switch_page("check_applicant.py")

st.caption("Based on real 2014 Lending Club loans that had already been approved.")
st.caption("**1.** Meet one client  →  **2.** Make a rule  →  **3.** Test the rule")
st.caption("Built by Nandita Ramakrishnan. 36-month loans only.")
