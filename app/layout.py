"""The parts that pages share: the look, the "Step 1 of 3" line, big numbers and person shapes."""
from base64 import b64encode
from html import escape

import streamlit as st

DASHBOARD = ("https://public.tableau.com/app/profile/nandita.ramakrishnan/viz/"
             "Loanapprovaldashboard_17979994470270/Loanapprovaldashboard")
GITHUB = "https://github.com/Nanditaramakrishnan/Loan-Default-Risk-Scoring"
LINKEDIN = "https://www.linkedin.com/in/nandita-r"
EMAIL = "nandita.ramkrishnan@gmail.com"
ACCENT, GRAY, INK = "#257de0", "#b0b7c0", "#191919"
PAID, NOT_PAID, SAID_NO = ACCENT, "#f47230", "#d3d8de"  # the colors of the person shapes

STYLE = """<style>
header[data-testid="stHeader"] { display: none; }
.stMainBlockContainer { max-width: 900px; padding-top: 1.75rem; padding-bottom: 2rem; }
.stMainBlockContainer h1 { padding: 0.25rem 0; }
.st-key-main button { padding: 0.7rem 1.5rem; }
.st-key-main button p { font-size: 1.1rem; font-weight: 600; }
.st-key-choice button { padding: 0.6rem 1rem; border-color: #6b7280; }
.st-key-choice button p { font-size: 1.05rem; font-weight: 600; }
.st-key-choice > * { flex: 1 1 0 !important; min-width: 0; }  /* exactly the same width */
.st-key-top button { padding: 0; min-height: 0; }
.st-key-top p { font-size: 0.9rem; color: #5c6470; }
.numbers { display: grid; gap: 0.75rem 1rem; }
.numbers b { display: block; font-size: 1.6rem; line-height: 1.3; font-weight: 600; color: #191919; }
.numbers span { font-size: 0.9rem; color: #5c6470; }
.people { margin-top: 0.4rem; }
.people img { display: block; width: 100%; height: auto; }
.key { display: flex; flex-wrap: wrap; gap: 0.2rem 1.1rem; margin-top: 0.6rem; font-size: 0.85rem; color: #191919; }
.key i { display: inline-block; width: 0.75rem; height: 0.75rem; border-radius: 3px; margin-right: 0.4rem; }
@media (max-width: 640px) {
  .stMainBlockContainer { padding-top: 1rem; }
  .stMainBlockContainer h1 { font-size: 1.75rem; }
  [data-testid="stHorizontalBlock"] { gap: 1rem; }
  .numbers { gap: 0.5rem 0.75rem; }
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


def people(groups, in_a_row, words, width="100%"):
    """Draw person shapes. groups is a list of (how many, color). words describe the picture for screen readers."""
    colors = [color for count, color in groups for _ in range(count)]
    shapes = "".join(
        f'<g transform="translate({14 * (n % in_a_row)} {26 * (n // in_a_row)})" fill="{color}">'
        '<circle cx="6" cy="4.5" r="3.5"/><path d="M1 22v-7a5 5 0 0 1 10 0v7z"/></g>'
        for n, color in enumerate(colors))
    rows = -(-len(colors) // in_a_row)
    wide, high = 14 * in_a_row - 2, 26 * rows - 3
    drawing = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{wide}" height="{high}" viewBox="0 0 {wide} {high}">'
               f"{shapes}</svg>")
    # Streamlit removes drawings written straight into the page, so this one goes in as a picture
    picture = b64encode(drawing.encode()).decode()
    st.html(f'<div class="people" style="max-width:{width}"><img alt="{escape(words)}" '
            f'src="data:image/svg+xml;base64,{picture}"></div>')


def built_by():
    """One small line: who made this, and how to reach her."""
    st.caption(f"Built by Nandita Ramakrishnan · [LinkedIn]({LINKEDIN}) · [Email](mailto:{EMAIL})")


def main_button(label, **options):
    """The one blue button that moves the visitor on."""
    with st.container(key="main"):
        return st.button(label, type="primary", key="next", **options)
