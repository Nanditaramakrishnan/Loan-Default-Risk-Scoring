"""Work out the points, the risk and the decision. Everything comes from scorecard.json."""
import json
import math
from bisect import bisect_right
from pathlib import Path

CARD = json.loads((Path(__file__).parent / "scorecard.json").read_text())


def points_for(name, value):
    """Points for one fact. None means the person did not answer."""
    rule = CARD["features"][name]
    if value is None:
        return rule["missing"]
    if "edges" in rule:
        return rule["points"][bisect_right(rule["edges"], value)]
    return rule["points"].get(value, rule["other"])


def best_points(name):
    """The most points anyone can get for this fact."""
    points = CARD["features"][name]["points"]
    return max(points.values() if isinstance(points, dict) else points)


def score(applicant):
    """Return the total points, and the points for each fact."""
    facts = {**applicant, "loan_to_income": applicant["loan_amnt"] / applicant["annual_inc"]}
    points = {name: points_for(name, facts[name]) for name in CARD["features"]}
    return CARD["start"] + sum(points.values()), points


def risk(total):
    """Turn points into the chance of going bad, with the correction found on 2014 loans."""
    doublings = (total - CARD["base_points"]) / CARD["points_to_double_odds"]
    good_odds = CARD["base_odds"] * 2 ** doublings
    bad_odds = math.exp(CARD["risk_shift"]) / good_odds
    return bad_odds / (1 + bad_odds)


def decide(total):
    if total >= CARD["approval_line"]:
        return "Approve"
    if total >= CARD["review_line"]:
        return "Review"
    return "Decline"


def outside_usual(applicant):
    """Names of the values that almost no loan in the training data had."""
    facts = {**applicant, "loan_to_income": applicant["loan_amnt"] / applicant["annual_inc"]}
    return [name for name, (low, high) in CARD["usual_range"].items() if not low <= facts[name] <= high]
