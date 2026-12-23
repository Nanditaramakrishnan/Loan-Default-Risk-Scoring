"""Page 1: what the project is, and what it found. All numbers are from the reports folder."""
import altair as alt
import pandas as pd
import streamlit as st

DASHBOARD = ("https://public.tableau.com/app/profile/nandita.ramakrishnan/viz/"
             "Loanapprovaldashboard_17979994470270/Loanapprovaldashboard")
GITHUB = "https://github.com/Nanditaramakrishnan/Loan-Default-Risk-Scoring"

# Total profit after costs, in millions of dollars (reports/final_test.md, 5% cost)
PROFITS = {
    "Approve everyone": {"2014": 48.83, "2015": -0.95},
    "My 570 rule": {"2014": 49.85, "2015": 7.03},
    "Lending Club's grade": {"2014": 45.73, "2015": 7.25},
}
COLORS = ["#257de0", "#f47230", "#00b894"]  # the same as reports/figures/final_test_profit.png
YEARS = {"2014": "2014|(used to choose the rule)", "2015": "2015|(final test)"}


def profit_chart():
    """Three bars for each year, with the profit written on each bar."""
    bars = pd.DataFrame([
        {"Plan": plan, "Year": YEARS[year], "Profit": profit,
         "Label": f"{'-' if profit < 0 else ''}${abs(profit):.2f}M"}
        for plan, years in PROFITS.items() for year, profit in years.items()])
    plans = list(PROFITS)
    base = alt.Chart(bars).encode(
        x=alt.X("Year:N", title=None, scale=alt.Scale(paddingInner=0.12, paddingOuter=0.03), axis=alt.Axis(labelExpr="split(datum.label, '|')", labelAngle=0,
                                                    labelFontSize=13, labelColor="#191919", ticks=False,
                                                    domain=False, labelPadding=10, labelLimit=0)),
        xOffset=alt.XOffset("Plan:N", sort=plans),
        # The profit is written on each bar, so the only grid line needed is zero
        y=alt.Y("Profit:Q", title=None, scale=alt.Scale(domain=[-5, 54], nice=False),
                axis=alt.Axis(values=[0], labels=False, ticks=False, domain=False, gridColor="#666666")),
        tooltip=["Plan", alt.Tooltip("Label", title="Profit after costs")],
    )
    columns = base.mark_bar(cornerRadiusEnd=4, align="center").encode(
        color=alt.Color("Plan:N", scale=alt.Scale(domain=plans, range=COLORS),
                        legend=alt.Legend(title=None, orient="top", labelFontSize=12, labelColor="#191919",
                                          columnPadding=8, symbolType="square")))
    text = {"fontSize": 12, "color": "#191919", "align": "center"}
    above = base.transform_filter("datum.Profit >= 0").mark_text(dy=-9, **text).encode(text="Label")
    below = base.transform_filter("datum.Profit < 0").mark_text(dy=11, **text).encode(text="Label")
    return (columns + above + below).properties(height=320).configure_view(stroke=None)


# ---------- Top ----------
st.title("Which loans should a lender approve?")
st.write("I used real past loans to build a simple score that helps a lender decide who gets a loan.")
if st.button("Check an applicant", type="primary", icon=":material/arrow_forward:", key="start"):
    st.switch_page("check_applicant.py")
st.caption("Built by Nandita Ramakrishnan")

# ---------- Three numbers ----------
cards = [("2.26M", "loans checked"), ("673K", "loans studied"), ("+\\$7.97M", "estimated extra profit in 2015")]
for column, (number, words) in zip(st.container(key="cards").columns(3), cards):
    column.container(border=True, height="stretch").markdown(f"## :primary[{number}]\n{words}")
st.caption("Extra profit is compared with approving everyone, on 36-month loans, "
           "assuming money costs the lender 5% a year.")

# ---------- Chart ----------
st.header("My rule beat approving everyone, but profit fell in 2015")
st.altair_chart(profit_chart(), width="stretch")
st.caption("Total profit after costs, on 36-month loans. Lending Club's grade approves the same share of people "
           "as my rule. 2015 has more loans than 2014.")

# ---------- How it works ----------
st.header("How it works")
steps = [
    ("1. Give a score", "Each person gets points from nine simple facts. More points means safer."),
    ("2. Draw a line", "Approve everyone with 570 points or more. I chose 570 using 2014 loans."),
    ("3. Test it later", "Try the rule once on loans from 2015, a year it was not built on."),
]
for column, (name, words) in zip(st.columns(3), steps):
    column.markdown(f"**{name}**  \n{words}")

# ---------- What I learned ----------
st.header("What I learned")
st.markdown("""
- Beating "approve everyone" does not mean big profits.
- Lending Club's own grade did just as well in 2015.
- My score guessed the risk too low.
- Too many close cases went to people to review.
""")
with st.expander("See the full details"):
    st.markdown("""
- **Total profit almost vanished.** The rule made \\$49.85M on 2014 loans, but only \\$7.03M on 2015 loans.
- **It did not beat Lending Club's own grades in the 2015 test.** The two made about the same profit.
- **It guessed the risk too low.** It expected 13.33% of the 2015 loans to go bad, and 14.88% did.
- **It sent too many files to people.** Close cases go to a reviewer. That meant 67.8 files a day, for a team
  assumed to handle 50.
""")

# ---------- Links ----------
st.header("See more")
left, right = st.columns(2)
left.link_button("Open the live dashboard", DASHBOARD, type="primary", width="stretch")
right.link_button("See the code on GitHub", GITHUB, width="stretch")
st.caption("The data only covers people Lending Club had already approved. Fairness has not been tested.")
