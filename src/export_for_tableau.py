"""Make two small files for the Tableau dashboard. Totals only, never single loans.

Run:  python src/export_for_tableau.py

dashboard/data/policy_scores.csv   one row per issue year and score (36-month loans)
dashboard/data/risk_by_group.csv   one row per group and loan length (all clean loans)
dashboard/answer_key.md            the right answers, for checking the dashboard

This only reads the database. Git ignores dashboard/data/.
"""
import duckdb
import pandas as pd

import model_settings as cfg
from approval_line import ROOT, profit_after_costs, run_sql
from model_tools import DATABASE

FOLDER = ROOT / "dashboard" / "data"
MAIN_COST = f"profit_cost_{cfg.MAIN_COST_RATE * 100:.0f}"


def policy_scores():
    """Add up the loans and the profit for each issue year and score."""
    years = []
    for year in cfg.DASHBOARD_YEARS:
        _, loans = run_sql(year, loans_only=True)
        if (loans["points"] % 1 != 0).any():
            raise SystemExit("STOPPED: some scores are not whole numbers.")
        # A few very low scores have only one loan, so the lowest scores share one row
        loans["score"] = loans["points"].clip(lower=cfg.LOWEST_SCORE_ROW)
        loans["issue_year"] = year
        for rate in cfg.COST_RATES:
            loans[f"profit_cost_{rate * 100:.0f}"] = profit_after_costs(loans, rate)
        years.append(loans)
    loans = pd.concat(years)
    totals = {"loans": ("id", "size"), "bad_loans": ("is_bad", "sum"), "amount_lent": ("funded_amnt", "sum")}
    for rate in cfg.COST_RATES:
        name = f"profit_cost_{rate * 100:.0f}"
        totals[name] = (name, "sum")
    return loans.groupby(["issue_year", "score"]).agg(**totals).round(2).reset_index()


def risk_by_group():
    """Group all clean loans in four ways. Each way covers every loan once."""
    with duckdb.connect(DATABASE, read_only=True) as con:
        table = con.execute("""
            WITH banded AS (
                -- The same income bands as sql/04_exploration.sql
                SELECT *, CASE WHEN annual_inc < 30000 THEN 1 WHEN annual_inc < 50000 THEN 2
                               WHEN annual_inc < 75000 THEN 3 WHEN annual_inc < 100000 THEN 4
                               WHEN annual_inc < 150000 THEN 5 ELSE 6 END AS income_order
                FROM loans
            ), purpose_order AS (
                -- Purposes run from the highest to the lowest bad rate on 36-month loans
                SELECT purpose, row_number() OVER (ORDER BY avg(is_bad) DESC) AS sort_order
                FROM loans WHERE term = 36 GROUP BY purpose
            ), stacked AS (
                SELECT 'Grade' AS group_type, grade AS group_name, ascii(grade) - 64 AS sort_order,
                       term, is_bad, int_rate FROM banded
                UNION ALL
                SELECT 'Purpose', upper(purpose[1]) || replace(purpose[2:], '_', ' '), sort_order,
                       term, is_bad, int_rate FROM banded JOIN purpose_order USING (purpose)
                UNION ALL
                SELECT 'Income band', ['Under $30k', '$30k to $50k', '$50k to $75k', '$75k to $100k',
                                       '$100k to $150k', '$150k or more'][income_order], income_order,
                       term, is_bad, int_rate FROM banded
                UNION ALL
                SELECT 'Issue year', issue_year::VARCHAR, issue_year, term, is_bad, int_rate FROM banded
            )
            SELECT group_type, group_name, sort_order, term, count(*) AS loans,
                   sum(is_bad)::BIGINT AS bad_loans, round(avg(int_rate), 4) AS avg_interest_rate
            FROM stacked GROUP BY ALL ORDER BY group_type, term, sort_order""").df()
    table["too_small"] = (table["loans"] < cfg.MIN_LOANS).map({True: "yes", False: "no"})
    return table


def line_results(scores, year, line):
    """What happens if we approve this score or more? Uses only the exported file."""
    everyone = scores[scores["issue_year"] == year]
    approved = everyone[everyone["score"] >= line]
    people = approved["loans"].sum()
    return {"year": year, "line": line, "people": people, "approved_pct": 100 * people / everyone["loans"].sum(),
            "bad_rate_pct": 100 * approved["bad_loans"].sum() / people, "profit": approved[MAIN_COST].sum()}


def write_answer_key(scores):
    rows = [line_results(scores, year, line) for year in cfg.DASHBOARD_YEARS for line in cfg.ANSWER_KEY_LINES]
    text = f"""# Answer key for the Tableau dashboard

Set the slider and the year, and the dashboard should show these numbers.

- 36-month loans only. "Approved" means this score or more.
- Profit is after a {cfg.MAIN_COST_RATE:.0%} yearly cost of money. **That cost is an assumption.**
- Worked out from `dashboard/data/policy_scores.csv` alone, by `src/export_for_tableau.py`.

| Issue year | Approval line | People approved | Percent approved | Bad rate | Total profit |
|---|---|---|---|---|---|
"""
    for row in rows:
        sign = "-" if row["profit"] < 0 else ""
        text += (f"| {row['year']} | {row['line']} | {row['people']:,} | {row['approved_pct']:.2f}% | "
                 f"{row['bad_rate_pct']:.2f}% | {sign}${abs(row['profit']) / 1e6:,.2f}M |\n")
    text += f"""
**Start the slider at {cfg.LOWEST_SCORE_ROW + 1}.** The row for {cfg.LOWEST_SCORE_ROW} holds everyone with {cfg.LOWEST_SCORE_ROW} points or less, because some of those scores had only one loan.

**570 is the final rule.** It was chosen on 2014 loans. The other lines are only here to check the slider, so 2015 results must not be used to pick a new one.
"""
    (ROOT / "dashboard" / "answer_key.md").write_text(text)
    return text


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    tables = {"policy_scores.csv": policy_scores(), "risk_by_group.csv": risk_by_group()}
    for name, table in tables.items():
        if table["loans"].min() < 2:
            raise SystemExit(f"STOPPED: a row in {name} describes a single loan.")
        table.to_csv(FOLDER / name, index=False)
        print(f"Saved {name}: {len(table)} rows. The smallest row has {table['loans'].min()} loans.")
    # Read the file back, so the answer key uses exactly what Tableau will see
    print(write_answer_key(pd.read_csv(FOLDER / "policy_scores.csv")))


if __name__ == "__main__":
    main()
