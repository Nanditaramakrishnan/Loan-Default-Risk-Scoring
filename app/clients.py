"""The three made-up clients, and the parts that Home and Step 1 share."""
import streamlit as st

from layout import numbers
from scorecard import CARD

# Client 1 is also the one on the home page
CLIENTS = [CARD["made_up_applicants"][name] for name in ("Applicant B", "Applicant A", "Applicant C")]
SAYS = {"Approve": "yes", "Review": "too close to call", "Decline": "no"}


def four_facts(client):
    numbers([(f"${client['annual_inc']:,}", "income a year"), (f"${client['loan_amnt']:,}", "loan wanted"),
             (f"{client['fico_range_low']}", "credit score"), (f"{client['dti']}%", "of income goes to debts")])


def save_answer(number, word):
    st.session_state["answers"] = {**st.session_state.get("answers", {}), number: word}


def yes_or_no(number):
    """Two buttons that look the same, so neither seems like the right answer."""
    with st.container(horizontal=True, key="choice"):
        st.button("Say yes", width="stretch", key="yes", on_click=save_answer, args=[number, "yes"])
        st.button("Say no", width="stretch", key="no", on_click=save_answer, args=[number, "no"])


def open_client(number):
    """Show this client in Step 1, with their own facts."""
    st.session_state["client_number"] = number
    st.session_state["client"] = CLIENTS[number - 1]
