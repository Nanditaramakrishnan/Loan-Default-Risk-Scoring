"""Is it true that "in the past, loans for this purpose were paid back less often"?

Run:  python src/check_loan_purpose.py

The letters say this when the loan reason is one of the three main reasons for a decline. So this finds every purpose
that can ever be a main reason, and compares it with all the other loans. It changes no points, rules or results.
"""
import sys
from itertools import product

import model_settings as cfg
from approval_line import ROOT
from model_tools import load_loans

sys.path.insert(0, str(ROOT / "app"))
from scorecard import CARD, best_points  # noqa: E402  (the website's own scoring code)

YEARS = [cfg.TRAIN_YEARS, (cfg.VALIDATION_YEAR,) * 2, (cfg.TEST_YEAR,) * 2]


def purposes_that_can_be_a_reason():
    """Try every possible mix of points that ends in a decline."""
    names = list(CARD["features"])
    choices = []
    for name in names:
        rule = CARD["features"][name]
        points = rule["points"].values() if isinstance(rule["points"], dict) else rule["points"]
        choices.append(sorted({*points, rule["missing"], rule["other"]}))
    best, found = [best_points(name) for name in names], set()
    for points in product(*choices):
        if CARD["start"] + sum(points) < CARD["review_line"]:
            lost = {name: top - got for name, top, got in zip(names, best, points)}
            if "purpose" in sorted(lost, key=lost.get, reverse=True)[:3]:
                found.add(points[names.index("purpose")])
    return [name for name, points in CARD["features"]["purpose"]["points"].items() if points in found]


def main():
    purposes = purposes_that_can_be_a_reason()
    print("Can be a main reason:", ", ".join(purposes))
    print("Share paid back in full: this purpose, then all other loans")
    for first, last in YEARS:
        features, is_bad, _ = load_loans(first, last)
        for name in purposes:
            this = (features["purpose"] == name).to_numpy()
            paid, others = 1 - is_bad[this].mean(), 1 - is_bad[~this].mean()
            print(f"{first}-{last}  {name:20} {this.sum():8,} loans  {paid:6.1%}  {others:6.1%}  {'less often' if paid < others else 'NOT TRUE'}")


if __name__ == "__main__":
    main()
