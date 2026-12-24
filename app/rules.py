"""Work out what happens when a lender says yes to everyone at or above a line.

Everything comes from rule_totals.json: each row is a score, its loans, its bad loans and its profit.
"""
import json
from pathlib import Path

TOTALS = json.loads((Path(__file__).parent / "rule_totals.json").read_text())
PRACTICE, TEST = "2014", "2015"
LINES = list(range(540, 641, 5))  # the places the slider can stop
NANDITAS_LINE = 570

# My own choices. They only change the sentences, never the numbers.
GOOD_BALANCE = 0.99      # "good balance" = at least 99% of the best profit on the slider
ABOUT_THE_SAME = 100_000  # profits less than $0.1 million apart are "about the same"


def results(year, line=0):
    """Add up the loans at or above the line. A line of 0 means yes to everyone."""
    rows = [row for row in TOTALS[year] if row[0] >= line]
    people, bad = sum(row[1] for row in rows), sum(row[2] for row in rows)
    return {"people": people, "bad": bad, "bad_share": bad / people, "profit": sum(row[3] for row in rows)}


def money(amount):
    return f"{'-' if amount < 0 else ''}${abs(amount) / 1e6:.2f}M"


def in_words(amount):
    """The size of a profit or a loss. The sentence says which one it is."""
    return f"${abs(amount) / 1e6:.2f} million"


def practice_sentence(line):
    """One sentence about a line, using the 2014 loans."""
    profits = {place: results(PRACTICE, place)["profit"] for place in LINES}
    best = max(profits, key=profits.get)
    if profits[line] >= GOOD_BALANCE * profits[best]:
        return "Good balance: the bad loans you avoid cost more than the good customers you lose."
    if line < best:
        return "Too easy: the riskiest people you say yes to lose you money."
    everyone, yes = results(PRACTICE), results(PRACTICE, line)
    lost = (everyone["people"] - everyone["bad"]) - (yes["people"] - yes["bad"])
    return f"Too strict: you turn away {lost:,} good customers who paid it all back."


def compare(mine, other):
    if abs(mine - other) < ABOUT_THE_SAME:
        return "about the same as"
    return "more than" if mine > other else "less than"


def test_sentence(mine, everyone, nanditas, same_rule=False):
    """One sentence about three profits from the 2015 loans."""
    against_all = compare(mine, everyone)
    if mine < 0:
        if against_all != "about the same as":
            against_all = "a smaller loss than" if mine > everyone else "a worse result than"
        return f"Your rule lost {in_words(mine)}, {against_all} saying yes to everyone."
    start = f"Your rule made {in_words(mine)}, {against_all} saying yes to everyone"
    if same_rule:
        return f"{start}. You picked the same rule as Nandita."
    against_hers = compare(mine, nanditas)
    return f"{start} {'and' if against_hers == against_all else 'but'} {against_hers} Nandita's rule."
