"""Step 2: move one line and see what it does to the 2014 loans."""
import altair as alt
import pandas as pd
import streamlit as st

from clients import CLIENTS
from layout import ACCENT, GRAY, INK, NOT_PAID, PAID, SAID_NO, main_button, people, step_top
from rules import (LINES, PRACTICE, change_in_words, money, out_of_100, out_of_100_sentence, practice_sentence,
                   results)
from scorecard import score

STYLE = """<style>
.stMainBlockContainer { padding-top: 1rem; }
.st-key-simple { margin-top: -0.4rem; }
.st-key-simple p { font-size: 0.8rem; line-height: 1.4; }
.key { font-size: 0.78rem !important; column-gap: 0.7rem !important; }
.ends { margin-top: -1rem; display: flex; justify-content: space-between; font-size: 0.9rem; color: #5c6470; }
.profit b { margin-right: 0.5rem; font-size: 2.5rem; line-height: 1.15; font-weight: 700; color: #191919; }
.profit span { font-size: 0.95rem; color: #5c6470; }
.tags { display: flex; flex-wrap: wrap; gap: 0.4rem; }
.tags span { padding: 0.2rem 0.6rem; border-radius: 1rem; font-size: 0.85rem; background: #eceff2; color: #191919; }
.tags .yes { background: #dbe9fb; color: #124f97; font-weight: 600; }
</style>"""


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


st.html(STYLE)
locked = st.session_state.get("rule")
practice = "This is your practice year: real loans from 2014." + ("" if locked else " Try as many rules as you like.")
step_top(2, "How strict should you be?",
         f"{practice}  \nMove the slider and watch what happens to the people and the profit.")
if st.session_state.get("seen_2015") and not locked:
    st.warning("You have now seen the 2015 results, so another try is not a fair test.")

line = st.slider("Lowest score that gets a yes", LINES[0], LINES[-1], locked["line"] if locked else LINES[0], step=5,
                 disabled=bool(locked), key="locked_line" if locked else "line")
st.html('<div class="ends"><span>Easy</span><span>Strict</span></div>')
if locked:
    st.caption("Your rule is locked.")

now = results(PRACTICE, line)
picture, result = st.columns([3, 2], gap="large")
with picture:
    groups = list(zip(out_of_100(line), (PAID, NOT_PAID, SAID_NO),
                      ("Got a yes and paid back", "Got a yes but didn't pay it all back", "Got a no")))
    people([(count, color) for count, color, _ in groups], 25,
           "100 people. " + ". ".join(f"{words}: {count}" for count, _, words in groups))
    st.html('<div class="key">' + "".join(f'<span><i style="background:{color}"></i>{words}: <b>{count}</b></span>'
                                          for count, color, words in groups) + "</div>")
    st.write(out_of_100_sentence(line))
with result:
    st.html(f'<div class="profit"><b>{money(now["profit"])}</b><span>total profit<br>{change_in_words(line)}</span></div>')
    answers = ["yes" if score(client)[0] >= line else "no" for client in CLIENTS]
    st.html('<div class="tags">' + "".join(f'<span class="{answer}">Client {number}: {answer}</span>'
                                           for number, answer in enumerate(answers, 1)) + "</div>")
    with st.container(key="simple"):
        st.caption("To keep it simple, everyone here gets a yes or a no. In real life, a person would check close cases.")
    st.info(practice_sentence(line))

if main_button("See the test" if locked else "Lock my rule and test it"):
    if not locked:
        st.session_state["rule"] = {"line": line, "fair": not st.session_state.get("seen_2015", False)}
    st.switch_page("results_2015.py")

with st.expander("See profit for every line"):
    st.altair_chart(profit_chart(line), width="stretch")
    st.caption(f"With your line, {now['people']:,} people get a yes, and {now['bad_share']:.2%} of their loans go bad.")
st.caption("36-month loans only. The 100 people are rounded. Profit is an estimate.")
