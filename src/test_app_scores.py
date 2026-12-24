"""Check that the website gives the same scores as the original scorecard.

Run:  python src/test_app_scores.py

It compares scores. It also checks one sentence in Step 3: that interest rates fell from 2014 to 2015
for every line on the slider.
"""
import sys

import joblib
import numpy as np

import model_settings as cfg
from approval_line import ROOT, run_sql
from model_tools import MODEL_FILE, add_up_points, load_loans, points_to_risk, shift_risk

sys.path.insert(0, str(ROOT / "app"))
import rules  # noqa: E402
import scorecard as app  # noqa: E402  (the website's own scoring code)

EXPECTED = {"Applicant A": (616, "Approve"), "Applicant B": (566, "Review"), "Applicant C": (558, "Decline")}


def main():
    card = joblib.load(MODEL_FILE)["scorecard"]
    loans, _, _ = load_loans(cfg.TRAIN_YEARS[0], cfg.TEST_YEAR)
    names = [name for name in card["rules"] if name != "loan_to_income"] + ["loan_amnt"]
    applicants = loans[names].astype(object).where(loans[names].notna(), None).to_dict("records")

    original = add_up_points(loans, card)
    website = np.array([app.score(person)[0] for person in applicants])
    different = int((original != website).sum())
    print(f"{len(loans):,} loans scored both ways. Different scores: {different}")

    totals = np.unique(original)
    risks = shift_risk(points_to_risk(totals), cfg.RISK_SHIFT)
    same_risk = np.allclose(risks, [app.risk(total) for total in totals], atol=1e-12)
    print(f"Same estimated risk for all {len(totals)} different scores: {same_risk}")

    same_examples = True
    for name, person in app.CARD["made_up_applicants"].items():
        total = app.score(person)[0]
        print(f"{name}: {total}, {app.decide(total)}")
        same_examples &= (total, app.decide(total)) == EXPECTED[name]

    lines = {559: "Decline", 560: "Review", 569: "Review", 570: "Approve"}
    same_lines = all(app.decide(total) == decision for total, decision in lines.items())
    print(f"Decisions change at the right scores: {same_lines}")

    before, after = (run_sql(int(year), loans_only=True)[1] for year in (rules.PRACTICE, rules.TEST))
    rates_fell = all(after.loc[after["points"] >= line, "int_rate"].mean()
                     < before.loc[before["points"] >= line, "int_rate"].mean() for line in [0, *rules.LINES])
    print(f"Average interest rate fell for every line: {rates_fell}")
    if different or not (same_risk and same_examples and same_lines and rates_fell):
        sys.exit("FAILED: the website does not match the original scorecard.")
    print("ALL PASSED")


if __name__ == "__main__":
    main()
