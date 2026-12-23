"""Open both pages and click around, without a browser.  Run:  python app/test_pages.py"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from check_applicant import HOMES, PURPOSES
from home import PROFITS
from scorecard import CARD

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

# The three buttons
page = open_page("check_applicant.py")
for button, points in enumerate(["616", "566", "558"]):
    page.button[button].click().run()
    assert page.metric[0].value == points, page.metric[0].value
    assert len(page.warning) == 1  # only the "this is a demo" message
print("The three examples show 616, 566 and 558")

# Unusual values give a warning
for box, value in [("fico_range_low", 640), ("loan_amnt", 60000), ("total_acc", 150)]:
    page.button[0].click().run()
    page.number_input(key=box).set_value(value).run()
    assert not page.exception and len(page.warning) > 1, box
page.button[0].click().run()
page.selectbox(key="emp_years").set_value(None).run()
assert not page.exception
print("Unusual values give a warning, and a blank job length works")

# Every choice in the lists is one the scorecard knows
assert set(PURPOSES) == set(CARD["features"]["purpose"]["points"])
assert set(HOMES) == set(CARD["features"]["home_ownership"]["points"])
print("ALL PASSED")
