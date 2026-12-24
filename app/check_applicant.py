"""Step 1: meet three made-up clients, say yes or no, then see what the score says. Nothing is saved."""
import json
from datetime import date
from html import escape
from pathlib import Path

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

import letter
import letter_settings as limits
from clients import CLIENTS, SAYS, four_facts, open_client, yes_or_no
from layout import main_button, step_top
from letter_checker import check
from scorecard import CARD, best_points, decide, outside_usual, risk, score

SAVED = json.loads((Path(__file__).parent / "saved_letter.json").read_text())  # a real AI letter for Client 3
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
.st-key-demo p { font-size: 0.8rem; }
.letter { white-space: pre-wrap; line-height: 1.6; }
.bar { position: relative; height: 72px; font-size: 0.8rem; color: #191919; }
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


def decision_box(decision, words):
    """A green, yellow or red box, with an icon."""
    if decision == "Approve":
        st.success(words, icon=":material/check_circle:")
    elif decision == "Review":
        st.warning(words, icon=":material/person_search:")
    else:
        st.error(words, icon=":material/cancel:")


def score_bar(total):
    """Draw the scores as a bar with three zones, and mark this person.

    The lines between the zones have no numbers, so Step 1 gives no hint for Step 2."""
    def place(points):
        return f"{100 * (points - LOWEST) / (HIGHEST - LOWEST):.2f}%"

    zones = [("Decline", LOWEST, REVIEW, "#e58a86"), ("Review", REVIEW, APPROVE, "#f2c14e"),
             ("Approve", APPROVE, HIGHEST, "#6fbf95")]
    parts = []
    for name, start, end, color in zones:
        width = 100 * (end - start) / (HIGHEST - LOWEST)
        parts.append(f'<div class="zone" style="left:{place(start)};width:{width:.2f}%;background:{color}"></div>')
        parts.append(f'<div class="text" style="left:{place((start + end) / 2)};top:50px">{name}</div>')
    parts.append(f'<div style="left:0;top:50px">{LOWEST}</div><div style="right:0;top:50px">{HIGHEST}</div>')
    parts.append(f'<div class="text person" style="left:clamp(55px, {place(total)}, calc(100% - 55px))">'
                 f'This person: {total}</div><div class="marker" style="left:{place(total)}"></div>')
    st.html(f'<div class="bar" role="img" aria-label="Score {total}, on a scale from {LOWEST} to {HIGHEST}. '
            f'The decision is {decide(total)}.">{"".join(parts)}</div>')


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


def save_change(name):
    """Runs when a visitor changes a box. "client" is the one place that holds the facts."""
    st.session_state["client"] = {**st.session_state["client"], name: st.session_state[name]}


def box(name):
    return {"key": name, "on_change": save_change, "args": [name]}


def change_client():
    """The boxes for changing the facts. The three easiest come first."""
    for name, value in applicant.items():
        st.session_state[name] = value  # fill the boxes. Streamlit forgets them while the section is closed
    if applicant != CLIENTS[number - 1]:
        st.button("Put this client back", key="put_back", on_click=open_client, args=[number])
    st.markdown(f"Score now: **{total} points**. The score says: **{SAYS[decision]}**.")
    first, second, third = st.columns(3)
    first.number_input("Credit score (FICO)", min_value=300, max_value=850, step=5, **box("fico_range_low"))
    second.number_input("Loan amount ($)", min_value=1, step=500, **box("loan_amnt"))
    third.number_input("Debt payments, % of income", min_value=0, max_value=100,
                       help="Monthly debt payments as a share of monthly income. "
                            "Leave out any mortgage payment and this new loan.", **box("dti"))
    with st.expander("Change more details"):
        left, right = st.columns(2)
        with left:
            st.number_input("Yearly income ($)", min_value=1, step=1000, **box("annual_inc"))
            st.number_input("Credit checks, last 6 months", min_value=0, max_value=50, **box("inq_last_6mths"))
            st.number_input("Credit accounts, ever", min_value=0, max_value=200,
                            help="All cards and loans this person has ever had, open or closed.", **box("total_acc"))
        with right:
            st.selectbox("Reason for the loan", PURPOSES, format_func=PURPOSES.get, **box("purpose"))
            st.selectbox("Home", HOMES, format_func=HOMES.get, **box("home_ownership"))
            st.selectbox("Years in current job", YEARS, format_func=YEARS.get, **box("emp_years"))


def show_letter(text, label, note=""):
    """The letter on the left, and the real reasons beside it."""
    page, checked = st.columns([3, 2], gap="large")
    with page:
        if note:
            st.info(note, icon=":material/info:")
        st.caption(label)
        with st.container(border=True):
            st.html(f'<div class="letter">{escape(text)}</div>')
    with checked:
        if not check(text, reasons):
            st.success("**Checked: the reasons match the score**", icon=":material/verified:")
        st.markdown("The real reasons, chosen by the scorecard:\n" + "\n".join(f"- {LABELS[name]}" for name in reasons))
        st.caption("Code checks each letter for missing or extra reasons, personal traits and made-up numbers. "
                   "It works from word lists, so it can miss things.")


def show_new_letter(new):
    """A letter asked for on this visit. A template is never called an AI letter."""
    if new["why_template"]:
        show_letter(new["text"], "Sample letter made from a template. Not a legal notice.",
                    f"{new['why_template']} This letter was made from a template, not by AI.")
    else:
        show_letter(new["text"], "Sample letter written by AI. Not a legal notice.")


def show_saved_letter(new):
    """The letter the AI wrote earlier, unless a new one worked."""
    if new and not new["why_template"]:
        show_new_letter(new)
    else:
        show_letter(SAVED["letter"], "Written by AI earlier and checked against the real reasons. "
                                     "Sample letter, not a legal notice.")


def what_happened(new):
    """A short note under the button, where the visitor is looking."""
    if not new["why_template"]:
        return "Your new letter is above."
    if new["why_template"] == letter.FAILED_CHECKS:
        return "The new letter did not pass our checks, so here is the letter the AI wrote earlier."
    return "The AI is busy right now, so here is the letter it wrote earlier."  # slow, busy or out of free letters


def decline_letter():
    """Client 3 has a saved letter. A client the visitor changed has none, so a button asks for one."""
    has_saved = SAVED["client"] == applicant and SAVED["reasons"] == reasons and not check(SAVED["letter"], reasons)
    new = st.session_state.get("letter")
    if new and new["for"] != applicant:  # the facts changed, so an old letter no longer fits
        new = None
    show = show_saved_letter if has_saved else show_new_letter

    place = st.empty()  # the letter stays on screen here while a new one is being written
    if has_saved or new:
        with place.container():
            show(new)
    if st.button("Write a new one live" if has_saved else "Write the decline letter", key="write"):
        with st.spinner("Writing the letter. This can take about 20 seconds."):
            text, why_template = get_letter(reasons)
        new = st.session_state["letter"] = {"for": applicant, "text": text, "why_template": why_template}
        with place.container():
            show(new)
    if has_saved and new:
        st.info(what_happened(new))
    st.caption("The AI (Google Gemini) sees only the decision and general reasons, never the facts about the client.")


# ---------- Who is being shown, and their score ----------
st.html(STYLE)
number = st.session_state.get("client_number", 1)
applicant = st.session_state.setdefault("client", CLIENTS[0])  # kept only while the page is open
facts = {**applicant, "loan_to_income": applicant["loan_amnt"] / applicant["annual_inc"]}
total, points = score(applicant)
decision = decide(total)
said = st.session_state.get("answers", {}).get(number)

step_top(1, "Meet three clients", "Look at the facts and say yes or no. Then see what the score says.")
with st.container(key="demo"):
    st.caption("This is a demo with made-up people, not a real lending decision. "
               "Please do not enter real personal details. Nothing is saved.")
with st.container(border=True):
    st.markdown(f"**Client {number} of {len(CLIENTS)}**")
    four_facts(applicant)
    if number > 1 and not said:  # Client 1 was already answered on the home page
        st.markdown("**Say yes or no?**")
        yes_or_no(number)

# ---------- The result, once there is an answer ----------
if number == 1 or said:
    you_said = f"You said {said}. " if said else ""
    words = {"Approve": "", "Review": " A person would take a closer look.", "Decline": ""}[decision]
    decision_box(decision, f"{you_said}**The score says: {SAYS[decision]}.**{words}")
    score_bar(total)
    for name in outside_usual(applicant):
        low, high = CARD["usual_range"][name]
        st.warning(f"**{LABELS[name]}: {show(name, facts[name])} is unusual.** Almost all the loans the scorecard "
                   f"learned from were between {show(name, low)} and {show(name, high)}, so do not trust this result.",
                   icon=":material/warning:")

    why, chance = st.columns([3, 2], gap="large")
    with why:
        lost = {name: best_points(name) - points[name] for name in points}
        reasons = [name for name in sorted(lost, key=lost.get, reverse=True) if lost[name] > 0][:3]
        st.markdown(f"**{'Where points were lost' if decision == 'Approve' else 'Main reasons'}**\n" + "\n".join(
            f"- {LABELS[name]}: {show(name, facts[name])} (**−{lost[name]} points**)" for name in reasons))
        if not reasons:
            st.write("Nowhere. This person has the most points possible.")
    with chance:
        st.markdown(f"**Estimated risk: {risk(total):.1%}**  \nWe estimate that about "
                    f"**{100 * risk(total):.0f} in 100** people with this score don't pay it all back.")

    if decision == "Decline":
        decline_letter()

    if number < len(CLIENTS):
        with st.container(key="main"):
            st.button("Next client", type="primary", key="next", on_click=open_client, args=[number + 1])
    elif main_button("Now make a rule for everyone"):
        st.switch_page("make_rule.py")

    with st.expander("Change this client and watch the score move"):
        change_client()
    with st.expander("See how the score was added up"):
        rows = [f"| {LABELS[name]} | {show(name, facts[name])} | +{points[name]} | +{best_points(name)} |"
                for name in points]
        st.markdown("\n".join([
            "| Fact | Answer | Points | Best possible |", "|---|---|---|---|",
            f"| Everyone starts with | | {LOWEST} | {LOWEST} |", *rows,
            f"| **Total** | | **{total}** | **{HIGHEST}** |",
        ]))
    with st.expander("Good to know"):
        st.markdown("""
- This covers 36-month loans only.
- Points lost are compared with the best possible answer.
- These are links found in past loans, not proven causes.
- The risk is an estimate. The true risk may be higher.
- The scorecard learned only from people Lending Club had already approved. Its fairness has not been tested.
""")

if number < len(CLIENTS) or not said:
    if st.button("Skip to making a rule", type="tertiary", key="skip"):
        st.switch_page("make_rule.py")
