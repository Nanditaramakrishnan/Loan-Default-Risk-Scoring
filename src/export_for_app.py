"""Save the scorecard as one small file for the website.

Run:  python src/export_for_app.py

Makes app/scorecard.json: the points, the decision lines, the 2014 risk correction,
the made-up applicants, and the usual range of each value. It holds no loans.
Everything is copied from the saved model and model_settings.py. Nothing is typed in.
"""
import json

import joblib

import model_settings as cfg
from approval_line import ROOT
from model_tools import MODEL_FILE, load_loans

APP_FILE = ROOT / "app" / "scorecard.json"
MIDDLE = [0.001, 0.999]  # "usual" = without the lowest and highest 1 in 1,000 training loans


def simple_rule(rule, points):
    """Join the bins and their points, so the app needs only one lookup."""
    simple = {"missing": int(points[-1]), "other": int(points[-2])}
    if rule["kind"] == "number":
        simple["edges"] = rule["edges"]  # a value equal to an edge goes in the higher bin
        simple["points"] = [int(points[n]) for n in range(len(rule["edges"]) + 1)]
    else:
        simple["points"] = {name: int(points[n]) for name, n in rule["groups"].items()}
    return simple


def main():
    card = joblib.load(MODEL_FILE)["scorecard"]
    training, _, _ = load_loans(*cfg.TRAIN_YEARS)

    numbers = [name for name in card["rules"] if name in cfg.NUMBER_FEATURES and name != "emp_years"]
    usual = {}
    for name in numbers + ["loan_amnt"]:
        low, high = training[name].quantile(MIDDLE)
        usual[name] = [round(float(low), 4), round(float(high), 4)]

    review_line, approval_line = cfg.REVIEW_GROUPS[cfg.FILES_PER_DAY]
    APP_FILE.write_text(json.dumps({
        "start": int(card["start"]),
        "features": {name: simple_rule(rule, card["points"][name]) for name, rule in card["rules"].items()},
        "approval_line": approval_line,
        "review_line": review_line,
        "base_points": cfg.BASE_POINTS,
        "base_odds": cfg.BASE_ODDS,
        "points_to_double_odds": cfg.POINTS_TO_DOUBLE_ODDS,
        "risk_shift": cfg.RISK_SHIFT,
        "usual_range": usual,
        "made_up_applicants": cfg.MADE_UP_APPLICANTS,
    }, indent=2) + "\n")
    print(f"Saved app/{APP_FILE.name}")


if __name__ == "__main__":
    main()
