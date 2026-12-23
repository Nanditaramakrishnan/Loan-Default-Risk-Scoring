"""The final test: do the fixed rules also work on 2015 loans?

Run:  python src/final_test.py --rehearse    test this code on the 2014 loans only
      python src/final_test.py               run the 2015 test ONCE and save the results

After the first real run, this only shows the saved results. It never tests again.
"""
import sys

import joblib
import matplotlib

matplotlib.use("Agg")  # save files without opening a window
import matplotlib.pyplot as plt
import pandas as pd

import model_settings as cfg
from approval_line import ROOT, bootstrap, compare, grade_shares, profit_after_costs, run_sql
from model_tools import MODEL_FILE, shift_risk, ten_groups
from review_group import busy_months, decide, three_groups

RESULT_FILE = MODEL_FILE.parent / "final_test.joblib"  # data/ is never committed
SCORES = cfg.REVIEW_GROUPS[cfg.FILES_PER_DAY]


def risk_check(loans):
    """Predicted against actual bad rate: overall, per group, and in 10 equal groups."""
    risk = shift_risk(loans["scorecard_risk"].to_numpy(), cfg.RISK_SHIFT)
    table = pd.DataFrame({"group": loans["points"].map(lambda p: decide(p, SCORES)),
                          "predicted": risk, "actual": loans["is_bad"]})
    by_group = table.groupby("group").mean().loc[["Approve", "Review", "Decline"]]
    by_group.loc["Everyone"] = [risk.mean(), loans["is_bad"].mean()]
    return by_group.reset_index(), ten_groups(risk, loans["is_bad"].to_numpy())


def test_year(year):
    """Apply the fixed rules to one year. Nothing is chosen here."""
    _, loans = run_sql(year, loans_only=True)
    loans["profit"] = profit_after_costs(loans, cfg.MAIN_COST_RATE)
    risk, ten = risk_check(loans)
    results = {"groups": three_groups(loans, SCORES), "risk": risk, "ten_groups": ten,
               "months": busy_months(loans, SCORES, cfg.FILES_PER_DAY)}

    # Scores under 520 count as 520. That changes no decision, as both are far below the line.
    loans["points"] = loans["points"].clip(lower=cfg.LINE_START)
    shares = grade_shares(loans, (loans["points"] >= cfg.APPROVAL_LINE).mean())
    totals, grade_totals = bootstrap(loans, loans["grade"].map(shares).to_numpy())
    plans, gaps, declined = compare(loans, cfg.APPROVAL_LINE, shares, totals, grade_totals)
    gaps["gap_per_loan"] = gaps["gap_millions"] * 1e6 / len(loans)
    return results | {"plans": plans, "gaps": gaps, "declined": declined, "grade_shares": shares}


def verdict(before, after):
    """Compare the main-case gain over approving everyone in the two years."""
    def gain(results):
        gaps = results["gaps"]
        return gaps[(gaps["cost_rate"] == cfg.MAIN_COST_RATE)
                    & (gaps["chosen_line_minus"] == "Approve everyone")].iloc[0]
    old, new = gain(before), gain(after)
    if new["gap_millions"] <= 0:
        return "failed"
    if new["low"] > 0 and new["gap_per_loan"] >= cfg.HELD_UP_SHARE * old["gap_per_loan"]:
        return "held up"
    return "got weaker"


def draw_chart(before, after):
    """Main case: total profit of the three plans, 2014 beside 2015."""
    ink, grey, grid = "#191919", "#666666", "#e4e4e4"
    names = {"Approve everyone": "#257de0", f"Scorecard: {cfg.APPROVAL_LINE} points or more": "#f47230",
             "Lending Club's grade, same share": "#00b894"}
    plt.rcParams.update({"font.size": 11, "text.color": ink, "axes.labelcolor": grey,
                         "xtick.color": ink, "ytick.color": grey, "axes.edgecolor": grid})
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    fig.subplots_adjust(left=0.10, right=0.97, top=0.76, bottom=0.08)
    for place, (name, color) in enumerate(names.items()):
        for x, results in enumerate([before, after]):
            plans = results["plans"]
            value = plans[(plans["cost_rate"] == cfg.MAIN_COST_RATE) & (plans["plan"] == name)].iloc[0]
            profit, spot = value["total_profit_millions"], x + (place - 1) * 0.26
            ax.bar(spot, profit, width=0.24, color=color, label=name if x == 0 else None)
            ax.annotate(f"{'-' if profit < 0 else ''}\\${abs(profit):.1f}M", (spot, profit), ha="center",
                        va="bottom" if profit >= 0 else "top", xytext=(0, 4 if profit >= 0 else -4),
                        textcoords="offset points", bbox={"color": "white", "pad": 1})
    ax.axhline(0, color=grey, linewidth=1)
    ax.margins(y=0.12)
    ax.set_xticks([0, 1], [f"{cfg.VALIDATION_YEAR} (used to choose the line)", f"{cfg.TEST_YEAR} (final test)"])
    ax.set_ylabel("Total profit after costs")
    ax.yaxis.set_major_formatter(lambda value, _: f"-\\${-value:.0f}M" if value < 0 else f"\\${value:.0f}M")
    ax.yaxis.grid(True, color=grid)
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    title = {"held up": "The 570 line beat approving everyone again, but profit fell sharply",
             "got weaker": "The 570 line's gain got weaker in 2015",
             "failed": "The 570 line did not beat approving everyone in 2015"}[verdict(before, after)]
    fig.text(0.02, 0.965, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.905, "36-month loans, with money costing 5% a year (assumption). 2015 has more loans than 2014",
             fontsize=10.5, color=grey, va="top")
    fig.legend(loc="upper left", bbox_to_anchor=(0.012, 0.865), ncols=3, frameon=False, fontsize=10.5,
               handlelength=1, handleheight=1)
    fig.savefig(ROOT / "reports" / "figures" / "final_test_profit.png", dpi=150, facecolor="white")
    plt.close(fig)


def show(results):
    for name, value in results.items():
        print(f"\n{name}\n{value.round(4).to_string(index=False) if isinstance(value, pd.DataFrame) else value}")


def main():
    if "--rehearse" in sys.argv:
        print(f"REHEARSAL on {cfg.VALIDATION_YEAR}. The {cfg.TEST_YEAR} loans are not touched.")
        show(test_year(cfg.VALIDATION_YEAR))
        return
    if RESULT_FILE.exists():
        print("The final test was already run. Showing the saved results.")
    else:
        joblib.dump({year: test_year(year) for year in (cfg.VALIDATION_YEAR, cfg.TEST_YEAR)}, RESULT_FILE)
    saved = joblib.load(RESULT_FILE)
    for year, results in saved.items():
        print(f"\n===== {year} =====")
        show(results)
    before, after = saved[cfg.VALIDATION_YEAR], saved[cfg.TEST_YEAR]
    print("\nVERDICT: the plan", verdict(before, after))
    draw_chart(before, after)


if __name__ == "__main__":
    main()
