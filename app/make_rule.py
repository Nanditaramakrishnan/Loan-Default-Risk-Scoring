"""Step 2: move one line and see what it does to the 2014 loans."""
import altair as alt
import pandas as pd
import streamlit as st

from layout import ACCENT, GRAY, INK, main_button, numbers, step_top
from rules import LINES, PRACTICE, money, practice_sentence, results


def profit_chart(line):
    """Profit for every place the slider can stop, with a marker for the visitor's line."""
    places = pd.DataFrame([{"Line": place, "Profit": results(PRACTICE, place)["profit"] / 1e6,
                            "Label": money(results(PRACTICE, place)["profit"])} for place in LINES])
    x = alt.X("Line:Q", title="Lowest score that gets a yes", scale=alt.Scale(domain=[LINES[0], LINES[-1]], nice=False),
              axis=alt.Axis(values=[540, 560, 580, 600, 620, 640], grid=False, format="d", labelFlush=False))
    y = alt.Y("Profit:Q", title=None, scale=alt.Scale(domain=[0, 60]),
              axis=alt.Axis(values=[0, 20, 40, 60], labelExpr="'$' + datum.value + 'M'", domain=False, ticks=False))
    tooltip = [alt.Tooltip("Line", title="Line"), alt.Tooltip("Label", title="Total profit")]
    curve = alt.Chart(places).mark_line(color=GRAY, strokeWidth=2).encode(x=x, y=y)
    hover = alt.Chart(places).mark_circle(size=300, opacity=0).encode(x=x, y=y, tooltip=tooltip)
    mine = places[places["Line"] == line]
    marker = alt.Chart(mine).mark_circle(size=160, color=ACCENT, opacity=1).encode(x=x, y=y, tooltip=tooltip)
    # The words move to the other side near the right edge, so they always fit
    left = line > 600
    words = alt.Chart(mine).mark_text(text="Your line", color=INK, fontSize=13, fontWeight="bold", dy=-16,
                                      align="right" if left else "left").encode(x=x, y=y)
    return (curve + marker + words + hover).properties(height=180).configure_view(stroke=None)


locked = st.session_state.get("rule")
step_top(2, "Make a rule", "Move the line. People at or above it get a yes.")
if st.session_state.get("seen_2015") and not locked:
    st.warning("You have now seen the 2015 results, so another try is not a fair test.")

if locked:
    line = st.slider("Your line", LINES[0], LINES[-1], locked["line"], step=5, disabled=True, key="locked_line")
    st.caption("Your rule is locked.")
else:
    line = st.slider("Your line", LINES[0], LINES[-1], LINES[0], step=5, key="line")

now = results(PRACTICE, line)
numbers([(f"{now['people']:,}", "people get a yes"), (f"{now['bad_share']:.1%}", "of their loans go bad"),
         (money(now["profit"]), "total profit")])
st.info(practice_sentence(line))
st.altair_chart(profit_chart(line), width="stretch")

if main_button("See the test" if locked else "Lock my rule and test it"):
    if not locked:
        st.session_state["rule"] = {"line": line, "fair": not st.session_state.get("seen_2015", False)}
    st.switch_page("results_2015.py")
st.caption("Total profit for each line, on real 36-month loans from 2014. Profit is an estimate.")
