"""Open both pages and click around, without a browser.  Run:  python app/test_pages.py"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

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

# Every choice in the lists is one the scorecard knows
assert set(PURPOSES) == set(CARD["features"]["purpose"]["points"])
assert set(HOMES) == set(CARD["features"]["home_ownership"]["points"])
print("ALL PASSED")
