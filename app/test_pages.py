"""Open every page and click around, without a browser.  Run:  python app/test_pages.py"""
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

import letter
import letter_settings as limits
import rules
from check_applicant import EXAMPLES, HOMES, PURPOSES
from about import PROFITS
from scorecard import CARD, risk

FOLDER = Path(__file__).parent


def open_page(name):
    page = AppTest.from_file(str(FOLDER / name), default_timeout=30).run()
    assert not page.exception, page.exception
    return page


# The home page: the question, both buttons, and an answer that never says "wrong"
HEADLINE = "162,570 people want a loan. About 1 in 7 won't pay it all back. Who would you say yes to?"
for word in ("yes", "no"):
    page = open_page("streamlit_app.py")
    assert page.title[0].value == HEADLINE
    page.button(key=word).click().run()
    said = " ".join(text.value for text in page.markdown)
    assert f"You said {word}." in said and "too close to call" in said and "credit score" in said
    assert "wrong" not in said and [button.label for button in page.button] == ["See why"]
print("Home: the headline numbers are right, and both answers work")

# Steps 2 and 3 use the numbers in dashboard/answer_key.md
key = (FOLDER.parent / "dashboard" / "answer_key.md").read_text()
for year in (rules.PRACTICE, rules.TEST):
    for line in (540, 570, 600):
        now = rules.results(year, line)
        share = now["people"] / rules.results(year)["people"]
        row = f"| {year} | {line} | {now['people']:,} | {share:.2%} | {now['bad_share']:.2%} | {rules.money(now['profit'])} |"
        assert row in key, row
assert [rules.money(rules.results(year)["profit"]) for year in ("2014", "2015")] == ["$48.83M", "-$0.95M"]
print("The totals match the answer key, and yes to everyone gives $48.83M and -$0.95M")


def words_on(page):
    parts = [*page.title, *page.caption, *page.info, *page.warning, *page.success, *page.error, *page.markdown, *page.get("html")]
    return " ".join(getattr(part, "value", None) or str(part.proto) for part in parts).replace("\\$", "$")


def step(name, **state):
    page = AppTest.from_file(str(FOLDER / name), default_timeout=30)
    for item, value in state.items():
        page.session_state[item] = value
    page.run()
    assert not page.exception, page.exception
    return page


# Step 2: every place on the slider shows its own numbers, and nothing gives away the test or Nandita's rule
NOT_FAIR = "You have now seen the 2015 results, so another try is not a fair test."
page = step("make_rule.py")
slider = page.slider(key="line")
assert (slider.min, slider.max, slider.step, slider.value) == (540, 640, 5, 540)
for line in rules.LINES:
    page.slider(key="line").set_value(line).run()
    now, said = rules.results("2014", line), words_on(page)
    for part in (f"{now['people']:,}", f"{now['bad_share']:.1%}", rules.money(now["profit"]), rules.practice_sentence(line)):
        assert part in said, (line, part)
    assert "2015" not in said and "570" not in said and "Nandita" not in said
assert NOT_FAIR in words_on(step("make_rule.py", seen_2015=True))
assert step("make_rule.py", rule={"line": 600, "fair": True}).slider(key="locked_line").disabled

# Step 3: right numbers and sentence for every line, the lock, and the warning on a second try
for line in rules.LINES:
    page = step("results_2015.py", rule={"line": line, "fair": True})
    now, said = rules.results("2015", line), words_on(page)
    for part in (f"{now['people']:,}", f"{now['bad_share']:.2%}", rules.money(now["profit"]), "2014 was practice. 2015 was the test."):
        assert part in said, (line, part)
    assert NOT_FAIR not in said and not page.slider and page.session_state["seen_2015"]
assert NOT_FAIR in words_on(step("results_2015.py", rule={"line": 600, "fair": False}))
page = step("results_2015.py")  # opened without a rule: no results
assert "2015" not in words_on(page) and page.button(key="next").label == "Make a rule"

# Ties, losses and wins, with made-up profits in millions
for mine, everyone, nanditas, same, expected in [
    (5, -1, 5, True, "made $5.00 million, more than saying yes to everyone. You picked the same rule as Nandita."),
    (5, -1, 5.05, False, "more than saying yes to everyone but about the same as Nandita's rule."),
    (6, -1, 5, False, "more than saying yes to everyone and more than Nandita's rule."),
    (2, 4, 5, False, "less than saying yes to everyone and less than Nandita's rule."),
    (-1, -1.05, 5, False, "lost $1.00 million, about the same as saying yes to everyone."),
    (-1, -2, 5, False, "lost $1.00 million, a smaller loss than saying yes to everyone."),
    (-2, -1, 5, False, "lost $2.00 million, a worse result than saying yes to everyone."),
]:
    sentence = rules.test_sentence(mine * 1e6, everyone * 1e6, nanditas * 1e6, same)
    assert sentence.endswith(expected), sentence
print("Steps 2 and 3 are right for all 21 lines, with ties, losses, the lock and the second-try warning")
assert "2015" not in words_on(open_page("check_applicant.py")) + words_on(open_page("home.py"))
assert "Based on real 2014 Lending Club loans that had already been approved." in words_on(open_page("home.py"))
for person in EXAMPLES.values():  # no hint about the lines before Step 3
    said = words_on(step("check_applicant.py", client=person)) + words_on(open_page("home.py"))
    assert not re.search(r"(?<![\d,])(560|569|570)\b", said), person  # 162,570 is a different number
print("Nothing before Step 3 mentions 2015, 560 or 570")

# The numbers in the chart are the ones in the report
report = (FOLDER.parent / "reports" / "final_test.md").read_text()
rows = {"Approve everyone": "Approve everyone", "My 570 rule": "570 line", "Lending Club's grade": "Grade line, same share"}
for plan, years in PROFITS.items():
    numbers = " | ".join(f"{'-' if profit < 0 else ''}${abs(profit):.2f}M" for profit in years.values())
    assert f"| 5% (main case) | {rows[plan]} | {numbers} |" in report.replace("**", ""), plan
print("The chart matches reports/final_test.md")

# The three buttons: right score, right decision, right heading, and only that button highlighted
page = open_page("check_applicant.py")
expected = [(616, "Approve", "Where points were lost"), (566, "Review", "Main reasons"), (558, "Decline", "Main reasons")]


def highlighted():
    return [button.label for button in page.button if button.proto.type == "primary" and button.key in EXAMPLES]


for button, (points, decision, heading) in enumerate(expected):
    page.button(key=list(EXAMPLES)[button]).click().run()
    boxes = {"Approve": page.success, "Review": page.warning, "Decline": page.error}[decision]
    assert len(boxes) == 2 and all(f"{decision}: {points} points" in box.value for box in boxes)
    assert page.subheader[0].value == heading
    assert highlighted() == [page.button(key=list(EXAMPLES)[button]).label]
    assert any(f"**{100 * risk(points):.0f} in 100**" in text.value for text in page.markdown)
print("The three examples show 616, 566 and 558")

# Changing a value removes the highlight
page.number_input(key="annual_inc").set_value(41000).run()
assert highlighted() == []
print("Changing a value removes the highlight")

# Unusual values give a warning
for box, value in [("fico_range_low", 640), ("loan_amnt", 60000), ("total_acc", 150)]:
    page.button(key=list(EXAMPLES)[0]).click().run()
    page.number_input(key=box).set_value(value).run()
    assert not page.exception and any("is unusual" in warning.value for warning in page.warning), box
page.button(key=list(EXAMPLES)[0]).click().run()
page.selectbox(key="emp_years").set_value(None).run()
assert not page.exception
print("Unusual values give a warning, and a blank job length works")

# ---------- The decline letter. A stand-in replaces the AI, so no test ever calls Google ----------
REASONS = ["fico_range_low", "inq_last_6mths", "purpose"]  # the real reasons for the Risky applicant
GOOD_LETTER = letter.template(REASONS).replace("Thank you for thinking of us.", "We wish you well.")
BAD_LETTER = GOOD_LETTER.replace("We wish you well.", "You are 70 years old.")


def write_with(answers, clicks=1):
    """Open the Risky applicant, click the letter button, and return the page and the calls to the stand-in."""
    calls = []

    def stand_in(key, reasons, problems=()):
        calls.append((reasons, list(problems)))
        answer = answers[min(len(calls), len(answers)) - 1]
        if isinstance(answer, Exception):
            raise answer
        return answer

    letter.ask_ai = stand_in
    page = AppTest.from_file(str(FOLDER / "check_applicant.py"), default_timeout=30)
    page.secrets[limits.KEY_NAME] = "test-key-not-real"
    page.run()
    page.button(key=list(EXAMPLES)[2]).click().run()
    for _ in range(clicks):
        page.button(key="write").click().run()
    assert not page.exception, page.exception
    return page, calls


def shows(page, words):
    parts = [*page.caption, *page.info, *page.success, *page.markdown, *page.get("html")]
    return any(words in (getattr(part, "value", None) or str(part.proto)) for part in parts)


AI_LABEL = "Sample letter written by AI. Not a legal notice."
page, calls = write_with([GOOD_LETTER])
assert calls == [(REASONS, [])] and shows(page, AI_LABEL) and shows(page, "Checked: the reasons match the score")
page.number_input(key="annual_inc").set_value(39000).run()
assert not shows(page, AI_LABEL)  # an old letter must not stay when a value changes
for button in (0, 1):  # no letter for Approve or Review
    page.button(key=list(EXAMPLES)[button]).click().run()
    assert "write" not in [item.key for item in page.button]

page, calls = write_with([BAD_LETTER, GOOD_LETTER])
assert len(calls) == 2 and "mentions a personal trait" in calls[1][1] and shows(page, AI_LABEL)
for answers, tries, why in [([BAD_LETTER], 2, "did not pass our checks"), ([""], 2, "did not pass our checks"),
                            ([RuntimeError("test-key-not-real")], 1, "not available right now")]:
    page, calls = write_with(answers)
    assert len(calls) == tries and shows(page, why) and not shows(page, AI_LABEL) and not shows(page, "70 years")
    assert not shows(page, "test-key-not-real")
page, calls = write_with([GOOD_LETTER], clicks=limits.LETTERS_PER_VISIT + 1)
assert len(calls) == limits.LETTERS_PER_VISIT and shows(page, "limit for AI letters has been reached")
assert letter.write_letter(limits.PLACEHOLDER, REASONS)[1] == "The AI is not set up yet."
print("Letters: only for Decline, second try, template, limits and hidden key all work")

# Every choice in the lists is one the scorecard knows
assert set(PURPOSES) == set(CARD["features"]["purpose"]["points"])
assert set(HOMES) == set(CARD["features"]["home_ownership"]["points"])
print("ALL PASSED")
