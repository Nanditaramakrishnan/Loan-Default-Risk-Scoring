"""Pick 25 declined 2015 applicants for the test of the real AI letters.

Run:  python src/pick_letter_applicants.py

Saves only the main reasons for each one in outputs/letter_test/reasons.json, which Git ignores.
No loan IDs and no facts about anyone. The next step is app/test_real_letters.py.
"""
import json
import sys

import model_settings as cfg
from approval_line import ROOT
from model_tools import load_loans

sys.path.insert(0, str(ROOT / "app"))
import scorecard as app  # noqa: E402  (the website's own scoring code)

HOW_MANY, SEED = 25, 2015
FILE = ROOT / "outputs" / "letter_test" / "reasons.json"


def main_reasons(person):
    """The same rule as the website: up to three facts that lost the most points."""
    _, points = app.score(person)
    lost = {name: app.best_points(name) - points[name] for name in points}
    return [name for name in sorted(lost, key=lost.get, reverse=True) if lost[name] > 0][:3]


def main():
    loans, _, _ = load_loans(cfg.TEST_YEAR, cfg.TEST_YEAR)
    names = list(app.CARD["made_up_applicants"]["Applicant A"])
    people = loans[names].astype(object).where(loans[names].notna(), None).to_dict("records")
    declined = loans[[app.decide(app.score(person)[0]) == "Decline" for person in people]]
    chosen = declined.sample(HOW_MANY, random_state=SEED)
    people = chosen[names].astype(object).where(chosen[names].notna(), None).to_dict("records")
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps([main_reasons(person) for person in people], indent=1))
    print(f"{len(declined):,} declined applicants in {cfg.TEST_YEAR}. Picked {len(chosen)} different ones, seed {SEED}.")


if __name__ == "__main__":
    main()
