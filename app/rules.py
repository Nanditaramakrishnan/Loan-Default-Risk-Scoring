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
VERY_FEW = 0.25          # a rule that says yes to under a quarter of people has "few loans left"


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


def kind(line):
    """Is this line easy, balanced or strict? Decided from the 2014 profits only."""
    profits = {place: results(PRACTICE, place)["profit"] for place in LINES}
    best = max(profits, key=profits.get)
    if profits[line] >= GOOD_BALANCE * profits[best]:
        return "balanced"
    return "easy" if line < best else "strict"


def good_turned_away(year, line):
    everyone, yes = results(year), results(year, line)
    return (everyone["people"] - everyone["bad"]) - (yes["people"] - yes["bad"])


# ---------- Step 2 ----------
def practice_sentence(line):
    """One sentence about a line, using the 2014 loans."""
    return {
        "easy": "Too easy: the riskiest people you say yes to lose you money.",
        "balanced": "Good balance: the bad loans you avoid cost more than the good customers you lose.",
        "strict": f"Too strict: you turn away {good_turned_away(PRACTICE, line):,} good customers "
                  "who paid it all back.",
    }[kind(line)]


def out_of_100(line):
    """Shrink the 2014 loans to 100 people: yes and paid back, yes but not paid back, and no.

    Round every group down, then give the people still missing to the groups that lost the most by rounding.
    """
    everyone, yes = results(PRACTICE)["people"], results(PRACTICE, line)
    exact = [100 * count / everyone for count in (yes["people"] - yes["bad"], yes["bad"], everyone - yes["people"])]
    people = [int(share) for share in exact]
    for group in sorted(range(3), key=lambda n: exact[n] - people[n], reverse=True)[:100 - sum(people)]:
        people[group] += 1
    return people


def out_of_100_sentence(line):
    paid, not_paid, _ = out_of_100(line)
    yes = paid + not_paid
    start = f"Out of 100 people, {yes or 'fewer than 1'} {'get' if yes > 1 else 'gets'} a yes."
    if not_paid == 0:
        return f"{start} Almost everyone who gets a yes pays it all back."
    return f"{start} {not_paid} of them {'don' if not_paid > 1 else 'doesn'}'t pay it all back."


def change_in_words(line):
    """How the profit differs from saying yes to everyone, in 2014."""
    change = results(PRACTICE, line)["profit"] - results(PRACTICE)["profit"]
    if abs(change) < ABOUT_THE_SAME:
        return "About the same as saying yes to everyone"
    return f"{money(abs(change))} {'more' if change > 0 else 'less'} than saying yes to everyone"


# ---------- Step 3 ----------
def why_sentence(line):
    """Why the rule did what it did on the 2015 loans."""
    everyone, yes = results(TEST), results(TEST, line)
    said_yes = yes["people"] / everyone["people"]
    avoided = everyone["bad"] - yes["bad"]
    avoided_share = avoided / everyone["bad"]
    if kind(line) == "easy":
        return (f"Your rule said yes to almost everyone, so it avoided very few bad loans "
                f"({avoided:,} of {everyone['bad']:,}).")
    if kind(line) == "balanced":
        return (f"Your rule turned away the riskiest people: it said no to {1 - said_yes:.1%} of people, "
                f"but avoided {avoided_share:.1%} of the bad loans.")
    if said_yes < VERY_FEW:
        return (f"Your rule said yes to only {said_yes:.1%} of people, so it avoided most bad loans "
                "but had few loans left to earn from.")
    saved = "saved more" if yes["profit"] > everyone["profit"] else "saved less"
    return (f"Your rule avoided {avoided_share:.1%} of the bad loans, which {saved} money than it lost by "
            f"turning away {good_turned_away(TEST, line):,} good customers.")


def against_nandita(mine, nanditas):
    """Better, worse or about the same as Nandita's rule, from two profits."""
    if abs(mine - nanditas) < ABOUT_THE_SAME:
        return "Your rule did about the same as Nandita's rule."
    return f"Your rule did {'better' if mine > nanditas else 'worse'} than Nandita's rule, by {in_words(mine - nanditas)}."


def look_back(line):
    """How the same two rules compared in 2014, or nothing if both are the same rule."""
    if line == NANDITAS_LINE:
        return ""
    (mine_before, hers_before), (mine_after, hers_after) = (
        (results(year, line)["profit"], results(year, NANDITAS_LINE)["profit"]) for year in (PRACTICE, TEST))
    if abs(mine_before - hers_before) < ABOUT_THE_SAME:
        return f"In 2014, the two rules made about the same: {in_words(hers_before)}."
    if mine_before > hers_before:
        return f"In 2014, your rule made more: {in_words(mine_before)} against {in_words(hers_before)}."
    amounts = f"{in_words(hers_before)} against your {in_words(mine_before)}"
    if mine_after - hers_after >= ABOUT_THE_SAME:
        return (f"In 2014, {NANDITAS_LINE} made more: {amounts}. "
                "The best rule one year may not be the best the next.")
    also = "also " if hers_after - mine_after >= ABOUT_THE_SAME else ""
    return f"In 2014, {NANDITAS_LINE} {also}made more: {amounts}."


def why_profit_fell(line):
    """One line on the drop in profit, or nothing if a profit went up.

    Checked in src/test_app_scores.py: the average interest rate fell for every line. But for a few strict
    lines the share of bad loans did not rise, so the second reason is left out there.
    """
    before, after = results(PRACTICE, line), results(TEST, line)
    if any(results(TEST, place)["profit"] >= results(PRACTICE, place)["profit"] for place in (line, 0, NANDITAS_LINE)):
        return ""
    more_bad = " and more loans went bad" if after["bad_share"] > before["bad_share"] else ""
    return f"Profit fell for everyone in 2015, because interest rates dropped{more_bad}."
