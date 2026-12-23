"""Page 2: type in some facts and see the points, the risk and the decision. Nothing is saved."""
import streamlit as st

from scorecard import CARD, best_points, decide, outside_usual, risk, score

PURPOSES = {
    "debt_consolidation": "Combine debts", "credit_card": "Pay off credit cards",
    "home_improvement": "Home improvement", "major_purchase": "Major purchase", "car": "Car",
    "medical": "Medical costs", "moving": "Moving", "vacation": "Holiday", "wedding": "Wedding",
    "house": "Buying a house", "small_business": "Small business", "other": "Something else",
}
HOMES = {"RENT": "Rents", "MORTGAGE": "Has a mortgage", "OWN": "Owns it, no mortgage"}
YEARS = {None: "Not given", 0: "Less than 1", **{n: str(n) for n in range(1, 10)}, 10: "10 or more"}

# For each fact: a short name, and why it can cost points
FACTS = {
    "fico_range_low": ("Credit score", "Lower credit scores are linked to more loans going bad."),
    "annual_inc": ("Yearly income", "Lower incomes are linked to more loans going bad."),
    "dti": ("Debt payments, % of income", "Paying more of your income towards debts is linked to more risk."),
    "inq_last_6mths": ("Recent credit checks", "More credit checks in the last 6 months are linked to more risk."),
    "loan_to_income": ("Loan ÷ income", "A bigger loan compared with income is linked to more risk."),
    "purpose": ("Reason for the loan", "Loans for this reason went bad more often than loans for the safest reasons."),
    "home_ownership": ("Home", "People with a mortgage had fewer loans go bad."),
    "emp_years": ("Years in job", "A shorter time in the job, or no answer, is linked to slightly more risk."),
    "total_acc": ("Credit accounts, ever", "Having had fewer credit accounts is linked to slightly more risk."),
}


def show(name, value):
    """Write a value the way a person would."""
    if name in ("annual_inc", "loan_amnt"):
        return f"\\${value:,.0f}"
    if name == "dti":
        return f"{value:g}%"
    if name == "loan_to_income":
        return f"{value:.2f}"
    names = {"purpose": PURPOSES, "home_ownership": HOMES, "emp_years": YEARS}.get(name)
    return names[value] if names else f"{value:g}"


def fill_in(applicant):
    """Put a made-up applicant into the boxes."""
    for name, value in applicant.items():
        st.session_state[name] = value


# The page opens with the first made-up applicant
examples = CARD["made_up_applicants"]
for name, value in next(iter(examples.values())).items():
    st.session_state.setdefault(name, value)

st.title("Check an applicant")
st.warning("**This is a demo, not a real lending decision.** It covers 36-month loans only. "
           "Please do not enter real personal details. This app does not save what you type.")

st.write("**Start with a made-up person**, then change anything you like:")
for column, (name, applicant) in zip(st.columns(len(examples)), examples.items()):
    column.button(name, on_click=fill_in, args=[applicant], width="stretch")

left, right = st.columns(2)
with left:
    st.number_input("Loan amount ($)", min_value=1, step=500, key="loan_amnt")
    st.number_input("Yearly income ($)", min_value=1, step=1000, key="annual_inc")
    st.number_input("Credit score (FICO)", min_value=300, max_value=850, step=5, key="fico_range_low")
    st.number_input("Monthly debt payments, as % of monthly income", min_value=0, max_value=100, key="dti",
                    help="Leave out any mortgage payment and this new loan.")
with right:
    st.selectbox("Reason for the loan", PURPOSES, format_func=PURPOSES.get, key="purpose")
    st.selectbox("Home", HOMES, format_func=HOMES.get, key="home_ownership")
    st.selectbox("Years in current job", YEARS, format_func=YEARS.get, key="emp_years")
    st.number_input("Credit checks in the last 6 months", min_value=0, max_value=50, key="inq_last_6mths")
    st.number_input("Credit accounts, ever", min_value=0, max_value=200, key="total_acc",
                    help="All cards and loans this person has ever had, open or closed.")

applicant = {name: st.session_state[name] for name in next(iter(examples.values()))}
facts = {**applicant, "loan_to_income": applicant["loan_amnt"] / applicant["annual_inc"]}
total, points = score(applicant)

st.header("Result")
for name in outside_usual(applicant):
    low, high = CARD["usual_range"][name]
    label = FACTS[name][0] if name in FACTS else "Loan amount"
    st.warning(f"**{label}: {show(name, facts[name])} is unusual.** Almost all the loans the scorecard learned from "
               f"were between {show(name, low)} and {show(name, high)}, so do not trust this result.")

approve, review = CARD["approval_line"], CARD["review_line"]
decision = decide(total)
if decision == "Approve":
    st.success(f"### Approve\n{approve} points or more.")
elif decision == "Review":
    st.info(f"### Review\n{review} to {approve - 1} points. A person would look at this file.")
else:
    st.error(f"### Decline\nBelow {review} points.")

left, right = st.columns(2)
left.metric("Total points", total, help="More points means safer.")
right.metric("Estimated risk of going bad", f"{risk(total):.1%}")
st.caption("The risk is corrected using 2014 loans. In the 2015 test, more loans went bad than this method expected, "
           "so the true risk may be higher.")

st.subheader("Main reasons for losing points")
lost = {name: best_points(name) - points[name] for name in points}
reasons = [name for name in sorted(lost, key=lost.get, reverse=True) if lost[name] > 0][:3]
if reasons:
    for name in reasons:
        label, why = FACTS[name]
        st.markdown(f"- **{label} ({show(name, facts[name])}): {lost[name]} below the best possible.** {why}")
else:
    st.write("None. This person has the most points possible.")

st.subheader("Points for each fact")
rows = [f"| {FACTS[name][0]} | {show(name, facts[name])} | +{points[name]} | +{best_points(name)} |" for name in points]
st.markdown("\n".join([
    "| Fact | Answer | Points | Best possible |", "|---|---|---|---|",
    f"| Everyone starts with | | {CARD['start']} | {CARD['start']} |", *rows,
    f"| **Total** | | **{total}** | **{CARD['start'] + sum(best_points(name) for name in points)}** |",
]))
st.caption("These are links found in past loans, not proven causes. The scorecard learned only from people "
           "Lending Club had already approved, and its fairness has not been tested.")
