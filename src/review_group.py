"""Split applicants into approve, review and decline. Uses 2014 loans only, never 2015.

Run:  python src/review_group.py

1. Count the files per working day for several possible review groups.
2. Describe the three groups, and check whether busy months cause a backlog.
3. Work out how many bad loans reviewers must catch to pay for the reviews.
4. Add up the points of three made-up applicants.
"""
import joblib
import pandas as pd

import model_settings as cfg
from approval_line import profit_after_costs, run_sql
from model_tools import MODEL_FILE, find_bin

DAYS_PER_MONTH = cfg.WORKING_DAYS / 12


def between(loans, scores):
    """The loans in the review group: first score up to, not including, the second."""
    return loans[(loans["points"] >= scores[0]) & (loans["points"] < scores[1])]


def decide(points, scores):
    return "Decline" if points < scores[0] else "Review" if points < scores[1] else "Approve"


def files_per_day(loans):
    """How many files a day would each possible review group send to the team?"""
    rows = [{"scores": "Everyone", "loans": len(loans), "files_per_day": len(loans) / cfg.WORKING_DAYS}]
    for low, high in cfg.REVIEW_OPTIONS:
        size = len(between(loans, (low, high)))
        rows.append({"scores": f"{low} to {high - 1}", "loans": size, "files_per_day": size / cfg.WORKING_DAYS})
    return pd.DataFrame(rows)


def three_groups(loans, scores):
    groups = loans["points"].map(lambda points: decide(points, scores))
    table = loans.groupby(groups).agg(people=("is_bad", "size"), bad_loans=("is_bad", "sum"),
                                      profit_per_loan=("profit", "mean"), total_profit=("profit", "sum"))
    table.insert(1, "share_pct", 100 * table["people"] / len(loans))
    table.insert(3, "bad_rate_pct", 100 * table["bad_loans"] / table["people"])
    return table.loc[["Approve", "Review", "Decline"]].rename_axis("group").reset_index()


def busy_months(loans, scores, files_a_day):
    """Files left over at the end of a month are carried into the next month."""
    rows, waiting = [], 0
    for month, files in between(loans, scores).groupby("issue_d").size().items():
        waiting = max(0, waiting + files - files_a_day * DAYS_PER_MONTH)
        rows.append({"month": f"{month:%B}", "files": files, "files_per_day": files / DAYS_PER_MONTH,
                     "waiting_at_month_end": waiting, "days_to_clear": waiting / files_a_day})
    return pd.DataFrame(rows)


def share_to_catch(review, cost_per_file, wrong_declines, without_reviews):
    """The share of bad loans reviewers must catch for the reviews to pay for themselves.

    Profit with reviews = good loans kept - bad loans missed - cost of the reviews.
    We find the catch share that makes this equal to the profit without reviews.
    Above 1 means that even catching every bad loan would not be enough.
    """
    good_profit = review.loc[review["is_bad"] == 0, "profit"].sum()
    bad_loss = -review.loc[review["is_bad"] == 1, "profit"].sum()
    can_miss = good_profit * (1 - wrong_declines) - cost_per_file * len(review) - without_reviews
    return 1 - can_miss / bad_loss


def break_even(review, cost_rate):
    """Compare reviews with two simple rules that need no reviewers."""
    simple_rules = {"Use the 570 line": review.loc[review["points"] >= cfg.APPROVAL_LINE, "profit"].sum(),
                    "Approve them all": review["profit"].sum()}
    return pd.DataFrame([
        {"cost_rate": cost_rate, "without_reviews": rule, "cost_per_file": cost, "wrong_declines": wrong,
         "must_catch_pct": 100 * share_to_catch(review, cost, wrong, profit)}
        for rule, profit in simple_rules.items() for cost in cfg.REVIEW_COSTS for wrong in cfg.WRONG_DECLINES])


def add_up(applicant, scorecard):
    """One line of points per fact about the applicant."""
    facts = applicant | {"loan_to_income": applicant["loan_amnt"] / applicant["annual_inc"]}
    rows = [{"fact": "Starting points", "value": "", "points": scorecard["start"]}]
    for name, rule in scorecard["rules"].items():
        number = find_bin(pd.Series([facts[name]]), rule)[0]
        rows.append({"fact": name, "value": facts[name], "points": scorecard["points"][name][number]})
    return pd.DataFrame(rows)


def main():
    _, loans = run_sql()
    loans["profit"] = profit_after_costs(loans, cfg.MAIN_COST_RATE)
    scores = cfg.REVIEW_GROUPS[cfg.FILES_PER_DAY]
    review = between(loans, scores)

    results = {"Files per working day": files_per_day(loans), "Three groups": three_groups(loans, scores),
               "Busy months": busy_months(loans, scores, cfg.FILES_PER_DAY),
               "Review group, good and bad loans": review.groupby("is_bad")["profit"]
               .agg(["size", "mean", "sum"]).reset_index(),
               "Share of bad loans to catch": break_even(review, cfg.MAIN_COST_RATE)}

    # The same answer if money costs the lender more or less
    others = [break_even(review.assign(profit=profit_after_costs(review, rate)), rate) for rate in cfg.COST_RATES]
    results["Other yearly costs"] = pd.concat(others, ignore_index=True).query("cost_per_file == @cfg.MAIN_REVIEW_COST")

    teams = []
    for files_a_day, cuts in cfg.REVIEW_GROUPS.items():
        months, catch = busy_months(loans, cuts, files_a_day), break_even(between(loans, cuts), cfg.MAIN_COST_RATE)
        catch = catch[(catch["cost_per_file"] == cfg.MAIN_REVIEW_COST) & (catch["without_reviews"] == "Use the 570 line")]
        groups = three_groups(loans, cuts).set_index("group")
        teams.append({"team_files_per_day": files_a_day, "review_scores": f"{cuts[0]} to {cuts[1] - 1}",
                      "files_per_day": months["files"].sum() / cfg.WORKING_DAYS,
                      "approve_pct": groups.loc["Approve", "share_pct"], "review_pct": groups.loc["Review", "share_pct"],
                      "decline_pct": groups.loc["Decline", "share_pct"],
                      "review_bad_rate_pct": groups.loc["Review", "bad_rate_pct"],
                      "busiest_month_files_per_day": months["files_per_day"].max(),
                      "longest_wait_days": months["days_to_clear"].max(),
                      "must_catch_pct_no_mistakes": catch["must_catch_pct"].iloc[0],
                      "must_catch_pct_10pct_wrong": catch["must_catch_pct"].iloc[1]})
    results["Team size"] = pd.DataFrame(teams)

    scorecard = joblib.load(MODEL_FILE)["scorecard"]
    for name, applicant in cfg.MADE_UP_APPLICANTS.items():
        table = add_up(applicant, scorecard)
        total = int(table["points"].sum())
        results[f"MADE UP: {name}, {total} points, {decide(total, scores)}"] = table

    for title, table in results.items():
        print(f"\n{title}\n{table.round(2).to_string(index=False)}")
    return results


if __name__ == "__main__":
    main()
