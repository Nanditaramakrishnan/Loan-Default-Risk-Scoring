"""Open every page and click around, without a browser.  Run:  python app/test_pages.py"""
import contextlib
import io
import json
import re
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

import letter
import letter_settings as limits
import rules
from about import PROFITS
from check_applicant import HOMES, PURPOSES
from clients import CLIENTS
from letter_checker import check
from scorecard import CARD, risk, score

FOLDER = Path(__file__).parent


def open_page(name):
    page = AppTest.from_file(str(FOLDER / name), default_timeout=30).run()
    assert not page.exception, page.exception
    return page


# The home page: the question, both buttons, and an answer that never says "wrong"
HEADLINE = "1 in 7 people won't pay their loan back in full. Would you lend to this person?"
for word in ("yes", "no"):
    page = open_page("streamlit_app.py")
    assert page.title[0].value == HEADLINE
    assert page.button(key="yes").proto.type == page.button(key="no").proto.type  # they must look equal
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
UNSEEN = "This is the real test: new loans from 2015 that you haven't seen."
NOT_FAIR = "You have now seen the 2015 results, so another try is not a fair test."
page = step("make_rule.py")
slider = page.slider(key="line")
assert (slider.min, slider.max, slider.step, slider.value) == (540, 640, 5, 540)
for line in rules.LINES:
    page.slider(key="line").set_value(line).run()
    now, said = rules.results("2014", line), words_on(page)
    hundred = rules.out_of_100(line)
    assert sum(hundred) == 100 and min(hundred) >= 0
    exact = [now["people"] - now["bad"], now["bad"], 162570 - now["people"]]
    assert all(abs(shown - 100 * count / 162570) < 1 for shown, count in zip(hundred, exact)), line
    tags = [f"Client {n}: {'yes' if points >= line else 'no'}" for n, points in enumerate((566, 616, 558), 1)]
    for part in (f"{now['people']:,}", f"{now['bad_share']:.2%}", rules.money(now["profit"]), *tags,
                 rules.practice_sentence(line), rules.out_of_100_sentence(line), rules.change_in_words(line)):
        assert part in said, (line, part)
    assert "This is your practice year: real loans from 2014. Try as many rules as you like." in said
    assert "2015" not in said and "570" not in said.replace("162,570", "") and "Nandita" not in said
assert rules.out_of_100_sentence(570) == "Out of 100 people, 92 get a yes. 12 of them don't pay it all back."
assert NOT_FAIR in words_on(step("make_rule.py", seen_2015=True))
assert step("make_rule.py", rule={"line": 600, "fair": True}).slider(key="locked_line").disabled

# Step 3: right numbers and sentence for every line, the lock, and the warning on a second try
for line in rules.LINES:
    page = step("results_2015.py", rule={"line": line, "fair": True})
    now, said = rules.results("2015", line), words_on(page)
    for part in (f"{now['people']:,}", f"{now['bad_share']:.2%}", rules.money(now["profit"]),
                 rules.money(rules.results("2014", line)["profit"]), rules.why_sentence(line), rules.why_profit_fell(line)):
        assert part in said, (line, part)
    assert ("the same rule as Nandita" in said) == (line == 570)
    assert rules.look_back(line) in said
    assert NOT_FAIR not in said and not page.slider and page.session_state["seen_2015"]
    assert UNSEEN in said
second = words_on(step("results_2015.py", rule={"line": 600, "fair": False}))
assert NOT_FAIR in second and UNSEEN not in second  # never say "you haven't seen" when they have
assert "as many rules" not in words_on(step("make_rule.py", rule={"line": 600, "fair": True}))
page = step("results_2015.py")  # opened without a rule: no results
assert "2015" not in words_on(page) and page.button(key="next").label == "Make a rule"

# Better, worse and about the same, with made-up profits in millions
for mine, nanditas, expected in [(5, 7, "worse than Nandita's rule, by $2.00 million."), (-1, 7, "worse than Nandita's rule, by $8.00 million."),
                                 (9, 7, "better than Nandita's rule, by $2.00 million."), (7.05, 7, "about the same as Nandita's rule.")]:
    assert rules.against_nandita(mine * 1e6, nanditas * 1e6).endswith(expected)

# The look back at 2014 fits each case
flipped = "The best rule one year may not be the best the next."
assert rules.look_back(590) == f"In 2014, 570 made more: $49.85 million against your $34.58 million. {flipped}"
assert [line for line in rules.LINES if flipped in rules.look_back(line)] == [575, 580, 585, 590, 595, 600, 605]
assert rules.look_back(540) == "In 2014, 570 also made more: $49.85 million against your $48.84 million."
assert rules.look_back(565) == "In 2014, the two rules made about the same: $49.85 million."
assert rules.look_back(570) == ""
assert [line for line in rules.LINES if rules.change_in_words(line).startswith("About the same")] == [540, 545, 550]

# Four kinds of rule get four kinds of reason. "More loans went bad" is said only where it is true
for line, start in [(540, "Your rule said yes to almost everyone"), (570, "Your rule turned away the riskiest people"),
                    (590, "Your rule avoided 62.6% of the bad loans"), (640, "Your rule said yes to only 0.6% of people")]:
    assert rules.why_sentence(line).startswith(start), line
assert [line for line in rules.LINES if "more loans went bad" not in rules.why_profit_fell(line)] == [625, 635]
real, rules.results = rules.results, lambda year, line=0: {"bad_share": 0.1, "profit": 5 if year == "2015" else 1}
assert rules.why_profit_fell(600) == ""  # if a profit went up, nothing is said
rules.results = real
print("Steps 2 and 3 are right for all 21 lines, with the lock and the second-try warning")
assert "2015" not in words_on(open_page("check_applicant.py")) + words_on(open_page("home.py"))
assert "Based on 162,570 real 2014 loans that Lending Club had already approved." in words_on(open_page("home.py"))
for number, client in enumerate(CLIENTS, 1):  # no hint about the lines before Step 3
    said = words_on(step("check_applicant.py", client=client, client_number=number, answers={number: "yes"}))
    said += words_on(open_page("home.py"))
    assert not re.search(r"(?<![\d,])(560|569|570)\b", said), number  # 162,570 is a different number
print("Nothing before Step 3 mentions 2015, 560 or 570")

# The numbers in the chart are the ones in the report
report = (FOLDER.parent / "reports" / "final_test.md").read_text()
rows = {"Approve everyone": "Approve everyone", "My 570 rule": "570 line", "Lending Club's grade": "Grade line, same share"}
for plan, years in PROFITS.items():
    numbers = " | ".join(f"{'-' if profit < 0 else ''}${abs(profit):.2f}M" for profit in years.values())
    assert f"| 5% (main case) | {rows[plan]} | {numbers} |" in report.replace("**", ""), plan
print("The chart matches reports/final_test.md")

# Step 3 and the About page each say once who built this, with both links
BUILT_BY = ("Built by Nandita Ramakrishnan · [LinkedIn](https://www.linkedin.com/in/nandita-r) · "
            "[Email](mailto:nandita.ramkrishnan@gmail.com)")
for page in (open_page("about.py"), step("results_2015.py", rule={"line": 600, "fair": True})):
    assert [text.value for text in page.caption].count(BUILT_BY) == 1 and words_on(page).count("Built by") == 1
print("Step 3 and the About page show who built this, with both links")

# The three clients: a question first, then the right score, words and next button
page = open_page("check_applicant.py")
expected = [(566, "too close to call", "Main reasons", "Next client"), (616, "yes", "Where points were lost", "Next client"),
            (558, "no", "Main reasons", "Now make a rule for everyone")]
for number, (points, says, heading, button) in enumerate(expected, 1):
    assert score(CLIENTS[number - 1])[0] == points and f"Client {number} of 3" in words_on(page)
    if number > 1:
        assert "Say yes or no?" in words_on(page) and "The score says" not in words_on(page) and not page.expander
        assert "next" not in [item.key for item in page.button]
        page.button(key="no").click().run()
        assert "You said no." in words_on(page)
    said = words_on(page)
    for part in (f"The score says: {says}.", f"This person: {points}", heading, f"**{100 * risk(points):.0f} in 100**"):
        assert part in said, (number, part)
    assert "wrong" not in said and page.button(key="next").label == button
    assert ("write" in [item.key for item in page.button]) == (number == 3)
    if number < 3:
        page.button(key="next").click().run()
        assert not page.exception, page.exception
print("The three clients show 566, 616 and 558, and Clients 2 and 3 ask first")

# Changing a client moves the score, and one button puts the client back
page = open_page("check_applicant.py")
page.number_input(key="fico_range_low").set_value(740).run()
assert "This person: 566" not in words_on(page)
page.button(key="put_back").click().run()
assert "This person: 566" in words_on(page) and "put_back" not in [item.key for item in page.button]

# Unusual values give a warning
for box, value in [("fico_range_low", 640), ("loan_amnt", 60000), ("total_acc", 150)]:
    page = open_page("check_applicant.py")
    page.number_input(key=box).set_value(value).run()
    assert not page.exception and any("is unusual" in warning.value for warning in page.warning), box
page = open_page("check_applicant.py")
page.selectbox(key="emp_years").set_value(None).run()
assert not page.exception
print("Changing a client works, unusual values give a warning, and a blank job length works")

# ---------- The decline letter. A stand-in replaces the AI, so no test ever calls Google ----------
REASONS = ["fico_range_low", "inq_last_6mths", "purpose"]  # the real reasons for Client 3
GOOD_LETTER = letter.template(REASONS).replace("Thank you for thinking of us.", "We wish you well.")
BAD_LETTER = GOOD_LETTER.replace("We wish you well.", "You are 70 years old.")


SAVED = json.loads((FOLDER / "saved_letter.json").read_text())
CHANGED = {**CLIENTS[2], "annual_inc": 39000}  # still a decline, but no longer Client 3
AI_LABEL, TEMPLATE_LABEL = "Sample letter written by AI.", "made from a template"
SAVED_LABEL = "Written by AI earlier and checked against the real reasons."
BUSY = "The AI is busy right now, so here is the letter it wrote earlier."


def write_with(answers, clicks=1, client=CLIENTS[2]):
    """Open Client 3, click the letter button, and return the page and the calls to the stand-in."""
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
    page.session_state["client_number"], page.session_state["client"] = 3, client
    page.session_state["answers"] = {3: "yes"}
    page.run()
    for _ in range(clicks):
        page.button(key="write").click().run()
    assert not page.exception, page.exception
    return page, calls


def shows(page, words):
    parts = [*page.caption, *page.info, *page.success, *page.markdown, *page.get("html")]
    return any(words in (getattr(part, "value", None) or str(part.proto)) for part in parts)


# After 10 letters in a day the AI is not asked again, whoever is visiting, and the saved letter stays
assert limits.LETTERS_PER_DAY == 10
for visitor in range(10):
    assert len(write_with([GOOD_LETTER])[1]) == 1
page, calls = write_with([GOOD_LETTER])
assert calls == [] and shows(page, BUSY) and shows(page, SAVED_LABEL) and not shows(page, TEMPLATE_LABEL)
limits.LETTERS_PER_DAY = 1000  # the tests below need more letters than that

# The old wording is gone, and the new wording is in the template
assert letter.DESCRIPTIONS["purpose"] == "In the past, loans for this purpose were paid back less often."
assert letter.DESCRIPTIONS["purpose"] in letter.template(REASONS)

# The saved letter is for Client 3's exact facts and real reasons, passes the checker and is not the template
assert SAVED["client"] == CLIENTS[2] and SAVED["reasons"] == REASONS
assert check(SAVED["letter"], REASONS) == [] and SAVED["letter"] != letter.template(REASONS)

# Client 3: the saved letter shows straight away, without asking the AI
page, calls = write_with([GOOD_LETTER], clicks=0)
assert calls == [] and shows(page, SAVED_LABEL) and shows(page, "Dear Applicant")
assert page.button(key="write").label == "Write a new one live" and not shows(page, TEMPLATE_LABEL)

# A new letter that works replaces it, also when the first try was bad
for answers, tries in [([GOOD_LETTER], 1), ([BAD_LETTER, GOOD_LETTER], 2)]:
    page, calls = write_with(answers)
    assert len(calls) == tries and calls[0] == (REASONS, []) and shows(page, AI_LABEL) and not shows(page, SAVED_LABEL)

# If a new letter fails, the saved one stays, with an honest note. The template is never shown here
for answers, tries, note in [([RuntimeError("test-key-not-real")], 1, BUSY), ([BAD_LETTER], 2, "did not pass our checks"),
                             ([""], 2, "did not pass our checks")]:
    page, calls = write_with(answers)
    assert len(calls) == tries and shows(page, note) and shows(page, SAVED_LABEL) and shows(page, "Dear Applicant")
    assert not shows(page, TEMPLATE_LABEL) and not shows(page, "70 years") and not shows(page, "test-key-not-real")
page, calls = write_with([GOOD_LETTER], clicks=limits.LETTERS_PER_VISIT + 1)
assert len(calls) == limits.LETTERS_PER_VISIT and shows(page, BUSY) and shows(page, SAVED_LABEL)

# If the AI never answers, or the tries together take too long, the page stops waiting on time and keeps the saved letter
def slow(seconds, answer):
    def stand_in(key, reasons, problems=()):
        time.sleep(seconds)
        return answer
    return stand_in


real_limit, limits.TIMEOUT_SECONDS = limits.TIMEOUT_SECONDS, 2  # 2 seconds here, so the test is quick
for seconds, answer in [(60, GOOD_LETTER), (1.5, BAD_LETTER)]:
    page, _ = write_with([GOOD_LETTER], clicks=0)
    letter.ask_ai = slow(seconds, answer)
    start = time.monotonic()
    page.button(key="write").click().run()
    assert 1.9 < time.monotonic() - start < 3.5 and not page.exception
    assert shows(page, BUSY) and shows(page, SAVED_LABEL) and not shows(page, TEMPLATE_LABEL)
limits.TIMEOUT_SECONDS = real_limit

# A failed call writes one line in the log: the kind of error and its code, never the message, which could hold the key
class BusyError(Exception):
    status_code = 503


class OddError(Exception):
    code = "test-key-not-real"  # a code that is not a number is never written


def log_of(stand_in, seconds=5):
    letter.ask_ai, log = stand_in, io.StringIO()
    with contextlib.redirect_stdout(log):
        letter.ask_in_time("test-key-not-real", REASONS, (), seconds)
    return log.getvalue()


def failing(error):
    def stand_in(*details):
        raise error
    return stand_in


for error, line in [(BusyError("test-key-not-real"), "BusyError, code 503"), (OddError("secret"), "OddError, code none")]:
    assert log_of(failing(error)) == f"LETTER CALL FAILED: {line}\n"
assert log_of(slow(3, GOOD_LETTER), seconds=0.2) == "LETTER CALL FAILED: TimeoutError, code none\n"
assert log_of(slow(0, GOOD_LETTER)) == ""  # nothing is written when the call works

# A changed client: no saved letter, and a template that is never called an AI letter
page, calls = write_with([GOOD_LETTER], clicks=0, client=CHANGED)
assert not shows(page, "Dear Applicant") and page.button(key="write").label == "Write the decline letter"
page, calls = write_with([RuntimeError("busy")], client=CHANGED)
assert shows(page, TEMPLATE_LABEL) and shows(page, "not available right now")
assert not shows(page, AI_LABEL) and not shows(page, SAVED_LABEL)
page, calls = write_with([GOOD_LETTER], client=CHANGED)
assert shows(page, AI_LABEL)
page.number_input(key="annual_inc").set_value(38500).run()
assert not shows(page, "Dear Applicant")  # an old letter must not stay when a value changes
assert letter.write_letter(limits.PLACEHOLDER, REASONS)[1] == "The AI is not set up yet."
print("Letters: the saved one, a new one, slow or busy, limits, templates and the hidden key all work")

# Every choice in the lists is one the scorecard knows
assert set(PURPOSES) == set(CARD["features"]["purpose"]["points"])
assert set(HOMES) == set(CARD["features"]["home_ownership"]["points"])
print("ALL PASSED")
