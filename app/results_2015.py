"""Step 3: the locked rule on the 2015 loans, beside two other rules."""
import altair as alt
import pandas as pd
import streamlit as st

from layout import ACCENT, DASHBOARD, GITHUB, GRAY, INK, built_by, main_button, step_top
from rules import (NANDITAS_LINE, PRACTICE, TEST, against_nandita, look_back, money, results, why_profit_fell,
                   why_sentence)

STYLE = """<style>
[data-testid="stElementToolbar"] { display: none; }  /* the small chart tools */
.years { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
.years div { padding: 0.75rem 1rem; border: 1px solid #d3d8de; border-radius: 0.5rem; }
.years .test { border: 2px solid #257de0; }
.years span { font-size: 0.95rem; color: #5c6470; }
.years b { display: block; font-size: 2.25rem; line-height: 1.2; font-weight: 700; color: #191919; }
@media (max-width: 640px) { .years b { font-size: 1.6rem; } }
</style>"""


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
        color=alt.Color("Rule:N", scale=alt.Scale(domain=names, range=[ACCENT, GRAY, GRAY][:len(names)]), legend=None))
    text = {"fontSize": 14, "fontWeight": "bold", "color": INK}
    above = base.transform_filter("datum.Profit >= 0").mark_text(dy=-10, **text).encode(text="Label")
    below = base.transform_filter("datum.Profit < 0").mark_text(dy=12, **text).encode(text="Label")
    return (columns + above + below).properties(height=260).configure_view(stroke=None)


st.html(STYLE)
rule = st.session_state.get("rule")
if not rule:
    step_top(3, "Did your rule work?", "Make your rule first. Then come back to test it.")
    if main_button("Make a rule"):
        st.switch_page("make_rule.py")
    st.stop()

st.session_state["seen_2015"] = True
line = rule["line"]
practice, test = results(PRACTICE, line), results(TEST, line)
same_rule = line == NANDITAS_LINE
if same_rule:  # one bar for both
    plans = {f"Your rule and Nandita's:|{line} or more": test, "No rule:|yes to everyone": results(TEST)}
else:
    plans = {f"Your rule:|{line} or more": test, "No rule:|yes to everyone": results(TEST),
             f"Nandita's rule:|{NANDITAS_LINE} or more": results(TEST, NANDITAS_LINE)}

step_top(3, "Did your rule work?", "This is the real test: new loans from 2015 that you haven't seen." if rule["fair"]
         else "This is the test year: loans from 2015.")  # on a second try, they have seen them
if not rule["fair"]:
    st.warning("You have now seen the 2015 results, so another try is not a fair test.")
st.html(f'''<div class="years"><div><span>Practice: 2014</span><b>{money(practice["profit"])}</b><span>your profit</span></div>
<div class="test"><span>Test: 2015</span><b>{money(test["profit"])}</b><span>your profit</span></div></div>''')
st.write(why_sentence(line))
st.caption(why_profit_fell(line))

if same_rule:
    st.info(f"**You chose {line} too, the same rule as Nandita.** So you share one bar.")
else:
    compared = against_nandita(test["profit"], results(TEST, NANDITAS_LINE)["profit"])
    st.info(f"**{compared}**  \n{look_back(line)}".replace("$", "\\$"))
st.caption("Total profit on 2015 loans")
st.altair_chart(bar_chart(plans), width="stretch")
st.caption(f"Nandita built this project. She chose {NANDITAS_LINE} using 2014 loans only.")

with st.expander("How we worked this out"):
    table = ["| 2015 | People who get a yes | Loans that go bad | Total profit |", "|---|---|---|---|"] + [
        f"| {name.replace('|', ' ')} | {plan['people']:,} | {plan['bad_share']:.2%} | "
        f"{money(plan['profit'])} |".replace("$", "\\$") for name, plan in plans.items()]
    st.markdown("\n".join(table) + f"""

- **Profit is an estimate.** It assumes money costs the lender 5% a year.
- **Lending Club's own grade made about the same** as Nandita's rule in 2015.
- **Some stricter rules made more than {NANDITAS_LINE} in 2015.** Changing the rule after seeing the test
  would not be fair.
- **The data only covers people Lending Club had already approved.** It says nothing about people it turned down.
- Only 36-month loans are used.
""")

with st.container(horizontal=True, vertical_alignment="center"):
    if st.button("Start again", key="again"):
        del st.session_state["rule"]
        st.switch_page("make_rule.py")
    st.caption("Your rule is locked.")

st.subheader("Want to see how I built this?", anchor=False)
with st.container(horizontal=True):
    if st.button("About this project", type="primary", key="about"):
        st.switch_page("about.py")
    st.link_button("Tableau dashboard", DASHBOARD)
    st.link_button("GitHub", GITHUB)
built_by()
