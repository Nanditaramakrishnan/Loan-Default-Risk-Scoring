"""The parts that every page shares: the look, the "Step 1 of 3" line and a row of numbers."""
from html import escape

import streamlit as st

DASHBOARD = ("https://public.tableau.com/app/profile/nandita.ramakrishnan/viz/"
             "Loanapprovaldashboard_17979994470270/Loanapprovaldashboard")
GITHUB = "https://github.com/Nanditaramakrishnan/Loan-Default-Risk-Scoring"
ACCENT, GRAY, INK = "#257de0", "#b0b7c0", "#191919"

STYLE = """<style>
.stMainBlockContainer { padding-top: 4.25rem; padding-bottom: 2rem; }
.st-key-main button { padding: 0.7rem 1.5rem; }
.st-key-main button p { font-size: 1.1rem; font-weight: 600; }
.st-key-top button { padding: 0; min-height: 0; }
.st-key-top p { font-size: 0.9rem; color: #5c6470; }
.numbers { display: grid; gap: 0.75rem 1rem; }
.numbers b { display: block; font-size: 1.6rem; line-height: 1.3; font-weight: 600; color: #191919; }
.numbers span { font-size: 0.9rem; color: #5c6470; }
@media (max-width: 640px) {
  .numbers { gap: 0.75rem; }
  .numbers b { font-size: 1.25rem; }
  .numbers.four { grid-template-columns: 1fr 1fr !important; }
}
</style>"""


def step_top(step, title, instruction):
    """The top of each step: a way back to the start, where we are, and one thing to do."""
    with st.container(horizontal=True, key="top", vertical_alignment="center"):
        if st.button("Loan Rule Lab", type="tertiary", key="home"):
            st.switch_page("home.py")
        st.markdown(f"Step {step} of 3", width="content")
    st.title(title, anchor=False)
    st.write(instruction)


def numbers(items):
    """A row of big numbers with a few words under each. Four of them become two rows on a phone."""
    cells = "".join(f"<div><b>{escape(number)}</b><span>{escape(words)}</span></div>" for number, words in items)
    four = " four" if len(items) == 4 else ""
    st.html(f'<div class="numbers{four}" style="grid-template-columns:repeat({len(items)}, 1fr)">{cells}</div>')


def main_button(label, **options):
    """The one blue button that moves the visitor on."""
    with st.container(key="main"):
        return st.button(label, type="primary", key="next", **options)
