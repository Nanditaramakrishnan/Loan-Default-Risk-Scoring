"""Are the prices right? Which borrowers pay too little interest for their risk?

Run:  python src/pricing_check.py --rehearse    use 2010-2014 loans only
      python src/pricing_check.py               also check the weak groups on 2015

1. Find the weakest groups on 2013-2014 loans, then see if they are weak again in 2015.
2. Compare 36- and 60-month loans, per $100 lent out for one year.
"""
import sys

import duckdb
import numpy as np
import pandas as pd

import model_settings as cfg
from model_tools import DATABASE

COST = cfg.MAIN_COST_RATE


def load(first_year, last_year):
    """One row per loan. Dollar-years = money lent out x years, as in sql/06_approval_line.sql."""
    with duckdb.connect(DATABASE, read_only=True) as con:
        loans = con.execute("""
            SELECT l.term, l.issue_year, l.grade, l.purpose, l.dti, l.fico_range_low, l.int_rate, l.is_bad,
                   l.funded_amnt, o.total_rec_int AS interest,
                   o.total_pymnt - o.collection_recovery_fee - l.funded_amnt AS net_profit,
                   o.total_rec_int / (l.int_rate / 100) AS dollar_years
            FROM loans l JOIN loan_outcomes o USING (id)
            WHERE l.issue_year BETWEEN ? AND ? ORDER BY l.id""", [first_year, last_year]).df()
    loans["profit"] = loans["net_profit"] - COST * loans["dollar_years"]
    return loans


def band(values, starts):
    names = [f"{low} to {high - 1}" for low, high in zip(starts, starts[1:])] + [f"{starts[-1]} or more"]
    return pd.cut(values, starts + [np.inf], right=False, labels=names).astype(str)


# ---------- 1. Weak groups ----------

def add_groups(loans):
    """Three ways to group: grade with purpose, with debt-to-income, with credit score."""
    return loans.assign(**{
        "purpose_group": loans["grade"] + ", " + loans["purpose"],
        "dti_group": loans["grade"] + ", debt-to-income " + band(loans["dti"], cfg.DTI_BANDS),
        "score_group": loans["grade"] + ", credit score " + band(loans["fico_range_low"], cfg.SCORE_BANDS)})


def per_100_lent(loans):
    return 100 * loans["profit"].sum() / loans["funded_amnt"].sum()


def describe(loans, column, name):
    """One group against all other loans from the same years."""
    inside = loans[column] == name
    group, others = loans[inside], per_100_lent(loans[~inside])
    profit, lent = group["profit"].to_numpy(), group["funded_amnt"].to_numpy()
    rng, n = np.random.default_rng(cfg.SEED), len(group)
    redraws = []
    for _ in range(cfg.BOOTSTRAP_ROUNDS):  # how much could luck move this group's result?
        drawn = rng.integers(0, n, n)
        redraws.append(100 * profit[drawn].sum() / lent[drawn].sum())
    low, high = np.percentile(redraws, [2.5, 97.5])
    result = per_100_lent(group)
    much_worse = result < 0 or result <= others - cfg.MUCH_LESS
    return {"group_type": column, "group": name, "loans": n, "bad_loans": group["is_bad"].sum(),
            "bad_rate_pct": 100 * group["is_bad"].mean(), "avg_rate_pct": group["int_rate"].mean(),
            "profit_per_100": result, "low": low, "high": high, "others_per_100": others,
            "total_profit": profit.sum(),
            # Extra yearly rate needed to reach zero profit, if nothing else changed
            "extra_rate_to_break_even": max(0, -100 * profit.sum() / group["dollar_years"].sum()),
            "weak": bool(much_worse and high < others)}  # and too far below the others to be luck


def all_groups(loans):
    """Every group with enough loans, from the weakest to the strongest."""
    tables = []
    for column in ["purpose_group", "dti_group", "score_group"]:
        table = loans.groupby(column).agg(loans=("profit", "size"), profit=("profit", "sum"), lent=("funded_amnt", "sum"))
        table["profit_per_100"] = 100 * table["profit"] / table["lent"]
        tables.append(table.rename_axis("group").reset_index().assign(group_type=column))
    table = pd.concat(tables, ignore_index=True)
    return table[table["loans"] >= cfg.MIN_LOANS].sort_values("profit_per_100").reset_index(drop=True)


# ---------- 2. 36 against 60 months ----------

def per_100_a_year(loans):
    """What happens to $100 lent out for one year?"""
    size = loans["dollar_years"].sum() / 100
    interest, kept = loans["interest"].sum() / size, loans["net_profit"].sum() / size
    return pd.Series({"loans": len(loans), "bad_loans": loans["is_bad"].sum(), "bad_rate_pct": 100 * loans["is_bad"].mean(),
                      "avg_rate_pct": loans["int_rate"].mean(), "interest": interest, "losses": interest - kept,
                      "cost_of_money": 100 * COST, "profit": kept - 100 * COST})


def compare_terms(loans):
    tables = {"Overall": loans.groupby("term")[list(loans)].apply(per_100_a_year).reset_index()}
    for column in ["issue_year", "grade"]:
        tables[f"By {column}"] = loans.groupby([column, "term"])[list(loans)].apply(per_100_a_year).reset_index()
    rng, gaps = np.random.default_rng(cfg.SEED), []
    parts = {term: part[["profit", "dollar_years"]].to_numpy() for term, part in loans.groupby("term")}
    for _ in range(cfg.BOOTSTRAP_ROUNDS):
        result = {}
        for term, part in parts.items():
            profit, years = part[rng.integers(0, len(part), len(part))].sum(axis=0)
            result[term] = 100 * profit / years
        gaps.append(result[60] - result[36])
    low, high = np.percentile(gaps, [2.5, 97.5])
    tables["60 minus 36 months"] = pd.DataFrame([{
        "gap": tables["Overall"]["profit"].iloc[1] - tables["Overall"]["profit"].iloc[0], "low": low, "high": high}])
    return tables


def main():
    old = add_groups(load(*cfg.PRICE_YEARS).query("term == @cfg.TERM"))
    groups = all_groups(old)
    weakest = groups.head(cfg.WEAKEST_GROUPS)
    picks = list(zip(weakest["group_type"], weakest["group"]))
    results = {"Average of all loans, per $100 lent": pd.DataFrame([{"2013-2014": per_100_lent(old)}]),
               "All groups, weakest first": groups,
               "The weakest groups, 2013-2014": pd.DataFrame([describe(old, *pick) for pick in picks])}
    if "--rehearse" not in sys.argv:
        new = add_groups(load(cfg.TEST_YEAR, cfg.TEST_YEAR).query("term == @cfg.TERM"))
        results["Average of all 2015 loans, per $100 lent"] = pd.DataFrame([{"2015": per_100_lent(new)}])
        results["The same groups, 2015"] = pd.DataFrame([describe(new, *pick) for pick in picks])
    results |= compare_terms(load(*cfg.TERM_YEARS))
    for title, table in results.items():
        print(f"\n{title}\n{table.round(3).to_string(index=False)}")
    return results


if __name__ == "__main__":
    main()
