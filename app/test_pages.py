"""Open both pages and click around, without a browser.  Run:  python app/test_pages.py"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

import letter
import letter_settings as limits
from check_applicant import HOMES, PURPOSES
from home import PROFITS
from scorecard import CARD, risk

FOLDER = Path(__file__).parent


def open_page(name):
    page = AppTest.from_file(str(FOLDER / name), default_timeout=30).run()
    assert not page.exception, page.exception
    return page


# The menu and the home page
assert "Which loans" in open_page("streamlit_app.py").title[0].value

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
    return [button.label for button in page.button if button.proto.type == "primary"]


for button, (points, decision, heading) in enumerate(expected):
    page.button[button].click().run()
    boxes = {"Approve": page.success, "Review": page.warning, "Decline": page.error}[decision]
    assert len(boxes) == 2 and all(f"{decision}: {points} points" in box.value for box in boxes)
    assert page.subheader[0].value == heading
    assert highlighted() == [page.button[button].label]
    assert any(f"**{100 * risk(points):.0f} in 100**" in text.value for text in page.markdown)
print("The three examples show 616, 566 and 558")

# Changing a value removes the highlight
page.number_input(key="annual_inc").set_value(41000).run()
assert highlighted() == []
print("Changing a value removes the highlight")

# Unusual values give a warning
for box, value in [("fico_range_low", 640), ("loan_amnt", 60000), ("total_acc", 150)]:
    page.button[0].click().run()
    page.number_input(key=box).set_value(value).run()
    assert not page.exception and any("is unusual" in warning.value for warning in page.warning), box
page.button[0].click().run()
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
    page.button[2].click().run()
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
    page.button[button].click().run()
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
