"""Step 1: type in some facts and see the points, the risk and the decision. Nothing is saved."""
from datetime import date
from html import escape

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

import letter
import letter_settings as limits
from layout import main_button, step_top
from letter_checker import check
from scorecard import CARD, best_points, decide, outside_usual, risk, score

EXAMPLES = CARD["made_up_applicants"]
EXAMPLE_NAMES = {"Applicant A": "Strong applicant", "Applicant B": "Close case", "Applicant C": "Risky applicant"}
PURPOSES = {
    "debt_consolidation": "Combine debts", "credit_card": "Pay off credit cards",
    "home_improvement": "Home improvement", "major_purchase": "Major purchase", "car": "Car",
    "medical": "Medical costs", "moving": "Moving", "vacation": "Holiday", "wedding": "Wedding",
    "house": "Buying a house", "small_business": "Small business", "other": "Something else",
}
HOMES = {"RENT": "Rents", "MORTGAGE": "Has a mortgage", "OWN": "Owns it, no mortgage"}
YEARS = {None: "Not given", 0: "Less than 1", **{n: str(n) for n in range(1, 10)}, 10: "10 or more"}
LABELS = {
    "loan_amnt": "Loan amount", "fico_range_low": "Credit score", "annual_inc": "Yearly income",
    "dti": "Debt payments", "inq_last_6mths": "Recent credit checks", "loan_to_income": "Loan size",
    "purpose": "Loan reason", "home_ownership": "Home", "emp_years": "Years in job", "total_acc": "Credit accounts, ever",
}

APPROVE, REVIEW = CARD["approval_line"], CARD["review_line"]
LOWEST = CARD["start"]
HIGHEST = LOWEST + sum(best_points(name) for name in CARD["features"])

STYLE = """<style>
.stMainBlockContainer { max-width: 1150px; }
.st-key-notes p, .st-key-demo p { font-size: 0.8rem; }
/* The short result under the example buttons is only for phones. It stays in view while typing. */
.st-key-phone_result { display: none; }
@media (max-width: 640px) {
  .st-key-phone_result { display: flex; background: white; }
  div:has(> .st-key-phone_result) { position: sticky; top: 3.75rem; z-index: 10; }
}
/* The chosen example is light blue, so the Next button is the only solid blue one */
.st-key-examples button[kind="primary"] { background: #e8f1fc; color: #1a5fb0; border-color: #257de0; }
.letter { white-space: pre-wrap; line-height: 1.6; }
.bar { position: relative; height: 92px; font-size: 0.8rem; color: #191919; }
.bar div { position: absolute; white-space: nowrap; }
.bar .zone { top: 26px; height: 18px; }
.bar .text { transform: translateX(-50%); }
.bar .person { top: 0; font-weight: 700; }
.bar .marker { top: 20px; height: 30px; width: 4px; margin-left: -2px; background: #191919;
               box-shadow: 0 0 0 2px white; border-radius: 2px; }
</style>"""


def show(name, value):
    """Write a value the way a person would."""
    if name in ("annual_inc", "loan_amnt"):
        return f"\\${value:,.0f}"
    if name == "dti":
        return f"{value:g}% of income"
    if name == "loan_to_income":
        return f"{value:.1%} of income"
    names = {"purpose": PURPOSES, "home_ownership": HOMES, "emp_years": YEARS}.get(name)
    return names[value] if names else f"{value:g}"


def fill_in(applicant):
    """Put a made-up applicant into the boxes."""
    for name, value in applicant.items():
        st.session_state[name] = value


def decision_box(decision, words):
    """A green, yellow or red box, with an icon."""
    if decision == "Approve":
        st.success(words, icon=":material/check_circle:")
    elif decision == "Review":
        st.warning(words, icon=":material/person_search:")
    else:
        st.error(words, icon=":material/cancel:")


def score_bar(total):
    """Draw the scores as a bar with three zones, and mark this person."""
    def place(points):
        return f"{100 * (points - LOWEST) / (HIGHEST - LOWEST):.2f}%"

    zones = [("Decline", LOWEST, REVIEW, "#e58a86"), ("Review", REVIEW, APPROVE, "#f2c14e"),
             ("Approve", APPROVE, HIGHEST, "#6fbf95")]
    parts = []
    for name, start, end, color in zones:
        width = 100 * (end - start) / (HIGHEST - LOWEST)
        parts.append(f'<div class="zone" style="left:{place(start)};width:{width:.2f}%;background:{color}"></div>')
        parts.append(f'<div class="text" style="left:{place((start + end) / 2)};top:70px">{name}</div>')
    for line in (REVIEW, APPROVE):
        parts.append(f'<div class="text" style="left:{place(line)};top:50px"><b>{line}</b></div>')
    parts.append(f'<div style="left:0;top:50px">{LOWEST}</div><div style="right:0;top:50px">{HIGHEST}</div>')
    parts.append(f'<div class="text person" style="left:clamp(55px, {place(total)}, calc(100% - 55px))">'
                 f'This person: {total}</div><div class="marker" style="left:{place(total)}"></div>')
    st.html(f'<div class="bar" role="img" aria-label="Score {total}, on a scale from {LOWEST} to {HIGHEST}. '
            f'Decline is below {REVIEW}. Approve starts at {APPROVE}.">{"".join(parts)}</div>')


@st.cache_resource
def letters_today():
    """Counts the AI letters for all visitors together. It stores only a date and a number."""
    return {"date": None, "count": 0}


def get_letter(reasons):
    """Return a letter and, if it is not from the AI, the reason why. Keeps to the limits."""
    try:
        key = st.secrets.get(limits.KEY_NAME, "")
    except StreamlitSecretNotFoundError:
        key = ""
    today, mine = letters_today(), st.session_state.get("my_letters", 0)
    if today["date"] != date.today():
        today.update(date=date.today(), count=0)
    if mine >= limits.LETTERS_PER_VISIT or today["count"] >= limits.LETTERS_PER_DAY:
        return letter.template(reasons), "The limit for AI letters has been reached."
    if key and key != limits.PLACEHOLDER:
        st.session_state["my_letters"] = mine + 1
        today["count"] += 1
    return letter.write_letter(key, reasons)


# ---------- Work out the result first, so it can be shown in two places ----------
st.html(STYLE)
# Open with the person from the home page, or the last one shown here, or the first example
for name, value in st.session_state.get("client", EXAMPLES["Applicant A"]).items():
    st.session_state.setdefault(name, value)
applicant = {name: st.session_state[name] for name in EXAMPLES["Applicant A"]}
st.session_state["client"] = applicant  # kept only while the page is open
facts = {**applicant, "loan_to_income": applicant["loan_amnt"] / applicant["annual_inc"]}
total, points = score(applicant)
decision = decide(total)

step_top(1, "Meet one client", "Change any fact and watch the score move.")
with st.container(key="demo"):
    st.caption(":material/info: **This is a demo, not a real lending decision.** It covers 36-month loans only. "
               "Please do not enter real personal details. This app does not save what you type.")

inputs, result = st.columns(2, gap="large")

# ---------- Left on a computer, first on a phone: the inputs ----------
with inputs:
    st.write("**Start with a made-up person**, then change anything you like:")
    with st.container(horizontal=True, gap="small", key="examples"):
        for name, example in EXAMPLES.items():
            # Highlighted only while every box still holds this example's values
            st.button(EXAMPLE_NAMES[name], key=name, on_click=fill_in, args=[example],
                      type="primary" if applicant == example else "secondary")
    with st.container(key="phone_result"):
        unusual = "  \nUnusual value: do not trust this result." if outside_usual(applicant) else ""
        decision_box(decision, f"**{decision}: {total} points**{unusual}")

    left, right = st.columns(2)
    with left:
        st.number_input("Loan amount ($)", min_value=1, step=500, key="loan_amnt")
        st.number_input("Yearly income ($)", min_value=1, step=1000, key="annual_inc")
        st.number_input("Credit score (FICO)", min_value=300, max_value=850, step=5, key="fico_range_low")
        st.number_input("Debt payments, % of income", min_value=0, max_value=100, key="dti",
                        help="Monthly debt payments as a share of monthly income. "
                             "Leave out any mortgage payment and this new loan.")
        st.number_input("Credit accounts, ever", min_value=0, max_value=200, key="total_acc",
                        help="All cards and loans this person has ever had, open or closed.")
    with right:
        st.selectbox("Reason for the loan", PURPOSES, format_func=PURPOSES.get, key="purpose")
        st.selectbox("Home", HOMES, format_func=HOMES.get, key="home_ownership")
        st.selectbox("Years in current job", YEARS, format_func=YEARS.get, key="emp_years")
        st.number_input("Credit checks, last 6 months", min_value=0, max_value=50, key="inq_last_6mths")

# ---------- Right on a computer, below on a phone: the result ----------
with result:
    rules = {"Approve": f"{APPROVE} points or more.",
             "Review": f"{REVIEW} to {APPROVE - 1} points. A person would look at this file.",
             "Decline": f"Below {REVIEW} points."}
    decision_box(decision, f"**{decision}: {total} points**  \n{rules[decision]}")
    score_bar(total)

    for name in outside_usual(applicant):
        low, high = CARD["usual_range"][name]
        st.warning(f"**{LABELS[name]}: {show(name, facts[name])} is unusual.** Almost all the loans the scorecard "
                   f"learned from were between {show(name, low)} and {show(name, high)}, so do not trust this result.",
                   icon=":material/warning:")

    number, sentence = st.columns([2, 3], vertical_alignment="center")
    number.metric("Estimated risk", f"{risk(total):.1%}")
    sentence.write(f"About **{100 * risk(total):.0f} in 100** people with this score did not pay it all back. "
                   "This is an estimate.")

    st.subheader("Where points were lost" if decision == "Approve" else "Main reasons")
    lost = {name: best_points(name) - points[name] for name in points}
    reasons = [name for name in sorted(lost, key=lost.get, reverse=True) if lost[name] > 0][:3]
    st.markdown("\n".join(f"- {LABELS[name]}: {show(name, facts[name])} (**−{lost[name]} points**)" for name in reasons)
                or "Nowhere. This person has the most points possible.")

    if decision == "Decline":
        if st.button("Write the decline letter", icon=":material/edit_document:", key="write"):
            with st.spinner("Writing and checking the letter..."):
                text, why_template = get_letter(reasons)
            st.session_state["letter"] = {"for": applicant, "text": text, "why_template": why_template}
        if st.session_state.get("letter", {}).get("for") == applicant:
            st.write("**Your letter is ready below.**")
        st.caption("The AI (Google Gemini) sees only the decision and general reasons, never the values you typed.")

    with st.expander("See how the score was added up"):
        rows = [f"| {LABELS[name]} | {show(name, facts[name])} | +{points[name]} | +{best_points(name)} |"
                for name in points]
        st.markdown("\n".join([
            "| Fact | Answer | Points | Best possible |", "|---|---|---|---|",
            f"| Everyone starts with | | {LOWEST} | {LOWEST} |", *rows,
            f"| **Total** | | **{total}** | **{HIGHEST}** |",
        ]))

    with st.container(key="notes"):
        st.caption("Points lost are compared with the best possible answer. These are links found in past loans, not "
                   "proven causes. The true risk may be higher than this estimate. "
                   "The scorecard learned only from people Lending Club had already approved, and its fairness has not "
                   "been tested.")

# ---------- The decline letter, across the page. It disappears if any value changes ----------
saved = st.session_state.get("letter")
if decision == "Decline" and saved and saved["for"] == applicant:
    st.header("The decline letter")
    page, checked = st.columns([3, 2], gap="large")
    with page:
        if saved["why_template"]:
            st.info(f"{saved['why_template']} This letter was made from a template, not by AI.", icon=":material/info:")
            st.caption("Sample letter made from a template. Not a legal notice.")
        else:
            st.caption("Sample letter written by AI. Not a legal notice.")
        with st.container(border=True):
            st.html(f'<div class="letter">{escape(saved["text"])}</div>')
    with checked:
        if not check(saved["text"], reasons):
            st.success("**Checked: the reasons match the score**", icon=":material/verified:")
        st.markdown("The real reasons, chosen by the scorecard:\n" + "\n".join(f"- {LABELS[name]}" for name in reasons))
        st.caption("Code checks each letter for missing or extra reasons, personal traits and made-up numbers. "
                   "It works from word lists, so it can miss things.")

# ---------- On to Step 2 ----------
if main_button("Now make a rule for everyone"):
    st.switch_page("make_rule.py")
