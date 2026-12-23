"""Find the scorecard approval line. Uses 2014 loans only, never 2015.

Run:  python src/approval_line.py

1. Correct the scorecard's risk level (the ranking stays the same).
2. Run sql/06_approval_line.sql, which adds costs and tests each line.
3. Use the bootstrap to see how certain the best line is.
4. Compare the chosen line with approving everyone and with Lending Club's grade.
"""
import duckdb
import matplotlib

matplotlib.use("Agg")  # save files without opening a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import model_settings as cfg
from load_data import DATA
from model_tools import DATABASE, find_level_shift, shift_risk, ten_groups

ROOT = DATA.parent
LINES = np.arange(cfg.LINE_START, cfg.LINE_END + 1, cfg.LINE_STEP)


def run_sql(year=cfg.VALIDATION_YEAR, loans_only=False):
    """Pass the settings to the SQL file. Return its tables and the loans.

    loans_only stops after the first statement, which makes one row per loan.
    """
    with duckdb.connect(DATABASE, read_only=True) as con:
        for name, value in {"term": cfg.TERM, "choose_year": year, "cost_rates": cfg.COST_RATES,
                            "line_start": cfg.LINE_START, "line_end": cfg.LINE_END,
                            "line_step": cfg.LINE_STEP}.items():
            con.execute(f"SET VARIABLE {name} = {value}")
        tables = {}
        for statement in con.extract_statements((ROOT / "sql" / "06_approval_line.sql").read_text()):
            result = con.execute(statement.query)
            if statement.type == duckdb.StatementType.SELECT:
                table = result.df()
                tables[table["title"].iloc[0]] = table.drop(columns="title")
            if loans_only:
                break
        loans = con.execute("SELECT * FROM scored ORDER BY id").df()
    return tables, loans


def correct_level(loans):
    """Shift every risk by the same amount (in log-odds) to match the 2014 bad rate."""
    before, is_bad = loans["scorecard_risk"].to_numpy(), loans["is_bad"].to_numpy()
    shift = find_level_shift(before, is_bad.mean())
    after = shift_risk(before, shift)
    groups = ten_groups(before, is_bad).rename(columns={"predicted": "before"})
    groups.insert(4, "after", ten_groups(after, is_bad)["predicted"])
    overall = pd.DataFrame([{"before": before.mean(), "after": after.mean(), "actual": is_bad.mean()}])
    print(f"Shift: {shift:+.4f} in log-odds. Ranking unchanged: "
          f"{np.array_equal(pd.Series(before).rank(), pd.Series(after).rank())}")
    return shift, overall, groups


def profit_after_costs(loans, rate):
    return (loans["net_profit"] - rate * loans["dollar_years"]).to_numpy()


def grade_shares(loans, share):
    """Approve grade A first, then B and so on, until `share` of loans is approved.

    The last grade is only partly approved. Every loan in it counts for that part,
    which is what choosing at random within the grade would give on average.
    """
    left, shares = share * len(loans), {}
    for grade, size in loans["grade"].value_counts().sort_index().items():
        shares[grade] = float(min(1.0, max(0.0, left / size)))
        left -= size
    return shares


def bootstrap(loans, by_grade):
    """Re-draw the loans many times. Return the total profit per line for each re-draw."""
    rng, n = np.random.default_rng(cfg.SEED), len(loans)
    points = loans["points"].to_numpy() - cfg.LINE_START
    size = cfg.LINE_END - cfg.LINE_START + 100
    profits = {rate: profit_after_costs(loans, rate) for rate in cfg.COST_RATES}
    totals = {rate: [] for rate in cfg.COST_RATES}
    grade_totals = {rate: [] for rate in cfg.COST_RATES}
    for _ in range(cfg.BOOTSTRAP_ROUNDS):
        times_drawn = np.bincount(rng.integers(0, n, n), minlength=n)
        for rate, profit in profits.items():
            drawn = times_drawn * profit
            per_point = np.bincount(points, drawn, minlength=size)
            at_or_above = per_point[::-1].cumsum()[::-1]  # profit of everyone with this score or more
            totals[rate].append(at_or_above[LINES - cfg.LINE_START])
            grade_totals[rate].append((drawn * by_grade).sum())
    return ({rate: pd.DataFrame(rows, columns=LINES) for rate, rows in totals.items()},
            {rate: np.array(rows) for rate, rows in grade_totals.items()})


def how_certain(totals, best_lines):
    """For each cost case: how often is each line the best, and which are about as good?"""
    summary, details = [], []
    for rate, table in totals.items():
        best = best_lines[rate]
        winners = table.idxmax(axis=1)
        behind = table.rsub(table[best], axis=0)  # how much less each line earns than the best
        low, high = np.percentile(behind, 2.5, axis=0), np.percentile(behind, 97.5, axis=0)
        similar = LINES[low <= 0]
        summary.append({"cost_rate": rate, "best_line": best, "usual_range_low": int(np.percentile(winners, 2.5)),
                        "usual_range_high": int(np.percentile(winners, 97.5)),
                        "about_as_good": ", ".join(map(str, similar))})
        details.append(pd.DataFrame({"cost_rate": rate, "line": LINES,
                                     "best_in_pct_of_redraws": [100 * (winners == line).mean() for line in LINES],
                                     "behind_best_low_millions": low / 1e6, "behind_best_high_millions": high / 1e6}))
    return pd.DataFrame(summary), pd.concat(details, ignore_index=True)


def compare(loans, line, shares, totals, grade_totals):
    """The chosen line against approving everyone, and against the grade."""
    rows, gaps, declined = [], [], []
    by_grade = loans["grade"].map(shares).to_numpy()
    plans = {f"Scorecard: {line} points or more": (loans["points"] >= line).to_numpy().astype(float),
             "Approve everyone": np.ones(len(loans)), "Lending Club's grade, same share": by_grade}
    main_profit = profit_after_costs(loans, cfg.MAIN_COST_RATE)
    for name, approved in plans.items():
        out = 1 - approved
        if out.sum() > 0:  # who does this plan turn down?
            declined.append({"plan": name, "declined_loans": out.sum(),
                             "bad_rate_pct": 100 * (out * loans["is_bad"]).sum() / out.sum(),
                             "avg_interest_rate_pct": (out * loans["int_rate"]).sum() / out.sum(),
                             "avg_profit_main_case": (out * main_profit).sum() / out.sum()})
    for rate in cfg.COST_RATES:
        profit = profit_after_costs(loans, rate)
        for name, approved in plans.items():
            rows.append({"cost_rate": rate, "plan": name, "approved_pct": 100 * approved.mean(),
                         "bad_rate_pct": 100 * (approved * loans["is_bad"]).sum() / approved.sum(),
                         "total_profit_millions": (approved * profit).sum() / 1e6,
                         "avg_profit": (approved * profit).sum() / approved.sum(),
                         "profit_per_100_lent": 100 * (approved * profit).sum() / (approved * loans["funded_amnt"]).sum()})
        chosen = plans[f"Scorecard: {line} points or more"]
        for name, other, redraws in [("Approve everyone", np.ones(len(loans)), totals[rate][cfg.LINE_START]),
                                     ("Lending Club's grade", by_grade, grade_totals[rate])]:
            low, high = np.percentile(totals[rate][line] - redraws, [2.5, 97.5]) / 1e6
            gap = ((chosen - other) * profit).sum() / 1e6
            gaps.append({"cost_rate": rate, "chosen_line_minus": name, "gap_millions": gap, "low": low, "high": high,
                         "verdict": "clear" if low > 0 or high < 0 else "not clear"})
    return pd.DataFrame(rows), pd.DataFrame(gaps), pd.DataFrame(declined)


def draw_chart(by_line, best_lines, line, title):
    ink, grey, grid = "#191919", "#666666", "#e4e4e4"
    colors = dict(zip(cfg.COST_RATES, ["#257de0", "#f47230", "#00b894"]))
    plt.rcParams.update({"font.size": 11, "text.color": ink, "axes.labelcolor": grey,
                         "xtick.color": grey, "ytick.color": grey, "axes.edgecolor": grid})
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    fig.subplots_adjust(left=0.10, right=0.97, top=0.82, bottom=0.12)
    for rate, table in by_line.groupby("cost_rate"):
        profit = table["total_profit_millions"]
        ax.plot(table["line"], profit, color=colors[rate], linewidth=2)
        best = best_lines[rate]
        ax.plot(best, profit[table["line"] == best], "o", color=colors[rate], markersize=9,
                markeredgecolor="white", markeredgewidth=2)
        name = f"{rate:.0%} cost" + (" (main case)" if rate == cfg.MAIN_COST_RATE else "")
        ax.annotate(name, (table["line"].iloc[0], profit.iloc[0]), xytext=(0, 8 if profit.iloc[0] > 0 else -18), textcoords="offset points")
    ax.set_ylim(bottom=-16)  # room for the 7% label under its line
    if line:
        ax.axvline(line, color=grey, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.annotate(f"Suggested line: {line}", (line, ax.get_ylim()[1]), xytext=(6, 0),
                    textcoords="offset points", va="top", color=grey, fontsize=10)
    ax.axhline(0, color=grey, linewidth=1)
    ax.set(xlabel="Approval line (approve this many scorecard points or more)", ylabel="Total profit after costs")
    ax.yaxis.set_major_formatter(lambda value, _: f"-${-value:.0f}M" if value < 0 else f"${value:.0f}M")
    ax.yaxis.grid(True, color=grid)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    fig.text(0.02, 0.965, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.905, f"36-month loans issued in {cfg.VALIDATION_YEAR}. Yearly costs are assumptions. "
             "Dots mark the highest point", fontsize=10.5, color=grey, va="top")
    fig.savefig(ROOT / "reports" / "figures" / "approval_line_profit.png", dpi=150, facecolor="white")
    plt.close(fig)


def main():
    tables, loans = run_sql()
    show = lambda name, table: print(f"\n{name}\n{table.round(4).to_string(index=False)}")

    shift, overall, groups = correct_level(loans)
    show("Risk level, overall", overall)
    show("Risk level, 10 groups", groups)
    for name, table in tables.items():
        show(name, table)

    line = cfg.APPROVAL_LINE
    shares = grade_shares(loans, (loans["points"] >= (line or cfg.LINE_START)).mean())
    totals, grade_totals = bootstrap(loans, loans["grade"].map(shares).to_numpy())
    best_lines = tables["3. Best line"].set_index("cost_rate")["best_line"].to_dict()
    certain, details = how_certain(totals, best_lines)
    show("How certain is the best line?", certain)
    show("Every line against the best one", details[details["line"] <= 600])

    results = {"shift": shift, "overall": overall, "groups": groups, "tables": tables,
               "certain": certain, "details": details, "shares": shares}
    if line:
        results["plans"], results["gaps"], results["declined"] = compare(loans, line, shares, totals, grade_totals)
        print("\nShare of each grade approved:", {g: round(s, 4) for g, s in shares.items()})
        show("The chosen line against the other plans", results["plans"])
        show("Who is declined?", results["declined"])
        show("Are the gaps real? (95% range)", results["gaps"])
    draw_chart(tables["1. By approval line"], best_lines, line, "The best approval line depends on what money costs the lender")
    return results


if __name__ == "__main__":
    main()
