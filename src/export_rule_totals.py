"""Copy the small totals the website needs for "Make a rule" and "Test the rule".

Run:  python src/export_rule_totals.py   (after src/export_for_tableau.py)

Reads dashboard/data/policy_scores.csv and makes app/rule_totals.json: for each year and score,
the number of loans, how many went bad, and the profit. 36-month loans only, and no single loans.
"""
import json

import pandas as pd

from approval_line import ROOT
from export_for_tableau import MAIN_COST

SOURCE = ROOT / "dashboard" / "data" / "policy_scores.csv"
APP_FILE = ROOT / "app" / "rule_totals.json"


def main():
    totals = pd.read_csv(SOURCE)[["issue_year", "score", "loans", "bad_loans", MAIN_COST]]
    if totals["loans"].min() < 2:
        raise SystemExit("STOPPED: a row describes a single loan.")
    years = []
    for year, rows in totals.groupby("issue_year"):
        rows = rows.drop(columns="issue_year").itertuples(index=False)
        lines = ",\n".join("  " + json.dumps(list(row)) for row in rows)
        years.append(f'"{year}": [\n{lines}\n]')
    APP_FILE.write_text("{\n" + ",\n".join(years) + "\n}\n")
    print(f"Saved app/{APP_FILE.name}: {len(totals)} rows. The smallest row has {totals['loans'].min()} loans.")


if __name__ == "__main__":
    main()
