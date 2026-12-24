"""Step 3: the locked rule on the 2015 loans, beside two other rules."""
import altair as alt
import pandas as pd
import streamlit as st

from layout import ACCENT, DASHBOARD, GITHUB, GRAY, INK, main_button, step_top
from rules import NANDITAS_LINE, PRACTICE, TEST, in_words, money, results, test_sentence


def bar_chart(plans):
    """One bar for each rule, with its profit written on it. Only the visitor's bar is blue."""
    bars = pd.DataFrame([{"Rule": name, "Profit": plan["profit"] / 1e6, "Label": money(plan["profit"])}
                         for name, plan in plans.items()])
    names = list(plans)
    top, bottom = bars["Profit"].max(), min(bars["Profit"].min(), 0)
    room = (top - bottom) * 0.15  # space for the numbers above and below the bars
    base = alt.Chart(bars).encode(
        x=alt.X("Rule:N", sort=names, title=None, scale=alt.Scale(paddingInner=0.35, paddingOuter=0.15),
                axis=alt.Axis(labelExpr="split(datum.label, '|')", labelAngle=0, labelFontSize=13, labelColor=INK,
                              labelLimit=0, labelPadding=8, ticks=False, domain=False)),
        y=alt.Y("Profit:Q", title=None, scale=alt.Scale(domain=[bottom - room, top + room], nice=False),
                axis=alt.Axis(values=[0], labels=False, ticks=False, domain=False, gridColor="#666666")),
        tooltip=[alt.Tooltip("Label", title="Total profit")])
    columns = base.mark_bar(cornerRadiusEnd=4).encode(
        color=alt.Color("Rule:N", scale=alt.Scale(domain=names, range=[ACCENT, GRAY, GRAY]), legend=None))
    text = {"fontSize": 14, "fontWeight": "bold", "color": INK}
    above = base.transform_filter("datum.Profit >= 0").mark_text(dy=-10, **text).encode(text="Label")
    below = base.transform_filter("datum.Profit < 0").mark_text(dy=12, **text).encode(text="Label")
    return (columns + above + below).properties(height=260).configure_view(stroke=None)


rule = st.session_state.get("rule")
if not rule:
    step_top(3, "Test the rule", "Make your rule first. Then come back to test it.")
    if main_button("Make a rule"):
        st.switch_page("make_rule.py")
    st.stop()

st.session_state["seen_2015"] = True
line = rule["line"]
plans = {f"Your rule|({line})": results(TEST, line), "Say yes|to everyone": results(TEST),
         f"Nandita's rule|({NANDITAS_LINE})": results(TEST, NANDITAS_LINE)}
mine, everyone, nanditas = (plan["profit"] for plan in plans.values())

step_top(3, "Test the rule", "Same rule, new people. Did it still work?")
if not rule["fair"]:
    st.warning("You have now seen the 2015 results, so another try is not a fair test.")
st.info(test_sentence(mine, everyone, nanditas, line == NANDITAS_LINE).replace("$", "\\$"))
st.caption("Total profit on 2015 loans")
st.altair_chart(bar_chart(plans), width="stretch")
st.markdown("**2014 was practice. 2015 was the test.**")
practice = in_words(results(PRACTICE, line)["profit"]).replace("$", "\\$")
st.caption(f"In practice, your rule made {practice}. Your rule is now locked.")

with st.expander("What to know about these numbers"):
    st.markdown(f"""
- **Profit is an estimate.** It assumes money costs the lender 5% a year.
- **Lending Club's own grade made about the same** as Nandita's rule in 2015.
- **Some stricter rules made more than {NANDITAS_LINE} in 2015.** Nandita chose {NANDITAS_LINE} using 2014 only.
  Changing it after seeing the test would not be fair.
- **The data only covers people Lending Club had already approved.** It says nothing about people it turned down.
""")
with st.expander("See the numbers in a table"):
    st.markdown("\n".join(["| 2015 | People who get a yes | Loans that go bad | Total profit |", "|---|---|---|---|"] + [
        f"| {name.replace('|', ' ')} | {plan['people']:,} | {plan['bad_share']:.2%} | "
        f"{money(plan['profit'])} |".replace("$", "\\$") for name, plan in plans.items()]))

if st.button("Start again", key="again"):
    del st.session_state["rule"]
    st.switch_page("make_rule.py")

st.subheader("Want to see how I built this?", anchor=False)
with st.container(horizontal=True):
    if st.button("About this project", type="primary", key="about"):
        st.switch_page("about.py")
    st.link_button("Tableau dashboard", DASHBOARD)
    st.link_button("GitHub", GITHUB)
