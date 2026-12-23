"""Draw the exploration charts from the results of sql/04_exploration.sql.

Run:  python src/make_charts.py

The numbers come straight from the SQL file, so the charts always match it.
Groups marked "too small" (fewer than 500 loans) are not drawn.
"""
import duckdb
import matplotlib

matplotlib.use("Agg")  # save files without opening a window
import matplotlib.pyplot as plt

from load_data import DATA

ROOT = DATA.parent
FIGURES = ROOT / "reports" / "figures"
COLORS = {36: "#257de0", 60: "#f47230"}  # a colour-blind-safe pair
INK, GREY, GRID = "#191919", "#666666", "#e4e4e4"

plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": GREY,
                     "xtick.color": GREY, "ytick.color": GREY, "axes.edgecolor": GRID})


def read_results():
    """Run the SQL file and return each result table, stored by its title."""
    results = {}
    with duckdb.connect(str(DATA / "loans.duckdb"), read_only=True) as con:
        for statement in con.extract_statements((ROOT / "sql" / "04_exploration.sql").read_text()):
            result = con.execute(statement.query)
            if statement.type == duckdb.StatementType.SELECT:
                table = result.df()
                if "bad_loans" in table:  # exact rate, so labels are rounded only once
                    table["bad_rate_pct"] = 100 * table["bad_loans"] / table["total_loans"]
                results[table["title"].iloc[0]] = table
    return results


def finish(fig, axes, title, subtitle, name):
    for ax in axes:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
        ax.set_axisbelow(True)
    fig.text(0.02, 0.965, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.905, subtitle, fontsize=10.5, color=GREY, va="top")
    fig.savefig(FIGURES / name, dpi=150, facecolor="white")
    plt.close(fig)


def grouped_columns(table, column, labels, title, subtitle, name):
    """Side-by-side columns: one pair (36 and 60 months) per group."""
    fig, ax = plt.subplots(figsize=(9, 5.2))
    fig.subplots_adjust(left=0.08, right=0.98, top=0.78, bottom=0.10)
    for term, shift in ((36, -0.17), (60, 0.17)):
        rows = table[(table["term"] == term) & (table["note"] != "too small")]
        places = [labels.index(value) + shift for value in rows[column]]
        bars = ax.bar(places, rows["bad_rate_pct"], width=0.31, color=COLORS[term], label=f"{term}-month loans")
        ax.bar_label(bars, fmt="%.1f%%", fontsize=9, color=INK, padding=2)
    # Drop the "1. " used for sorting, and stop matplotlib reading $ as maths
    names = [label.split(". ")[-1].replace("$", r"\$") for label in labels]
    ax.set_xticks(range(len(labels)), names)
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter("{x:.0f}%")
    ax.yaxis.grid(True, color=GRID)
    ax.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(-0.02, 1.0))
    finish(fig, [ax], title, subtitle, name)


def purpose_chart(table):
    """One panel per term, both in the same order so they are easy to compare."""
    big = table[table["note"] != "too small"]
    order = big[big["term"] == 36].sort_values("bad_rate_pct")["purpose"].tolist()
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.8), sharey=True, sharex=True)
    fig.subplots_adjust(left=0.17, right=0.97, top=0.80, bottom=0.07, wspace=0.08)
    for ax, term in zip(axes, (36, 60)):
        rates = big[big["term"] == term].set_index("purpose")["bad_rate_pct"]
        for place, purpose in enumerate(order):
            if purpose in rates:
                ax.barh(place, rates[purpose], height=0.55, color=COLORS[term])
                ax.text(rates[purpose] + 0.6, place, f"{rates[purpose]:.1f}%", va="center", fontsize=9)
            else:
                ax.text(0.6, place, "too few loans to judge", va="center", fontsize=9, color=GREY)
        ax.set_title(f"{term}-month loans", loc="left", fontsize=11, color=INK)
        ax.xaxis.set_major_formatter("{x:.0f}%")
        ax.xaxis.grid(True, color=GRID)
        ax.set_xlim(0, 42)
    axes[0].set_yticks(range(len(order)), [p.replace("_", " ").capitalize() for p in order])
    finish(fig, axes, "Small business loans go bad most often",
           "Percent of loans charged off, by loan purpose", "bad_rate_by_purpose.png")


def year_chart(table):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    fig.subplots_adjust(left=0.08, right=0.95, top=0.78, bottom=0.10)
    for term in (36, 60):
        rows = table[(table["term"] == term) & (table["note"] != "too small")]
        years, rates = rows["issue_year"].tolist(), rows["bad_rate_pct"].tolist()
        ax.plot(years, rates, color=COLORS[term], linewidth=2, marker="o", markersize=8,
                markeredgecolor="white", markeredgewidth=2, label=f"{term}-month loans")
        for year, rate in zip(years, rates):
            ax.annotate(f"{rate:.1f}%", (year, rate), xytext=(0, 9),
                        textcoords="offset points", ha="center", fontsize=9.5)
    ax.set_ylim(0, 32)
    ax.set_xticks(sorted(table[table["note"] != "too small"]["issue_year"].unique()))
    ax.yaxis.set_major_formatter("{x:.0f}%")
    ax.yaxis.grid(True, color=GRID)
    ax.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(-0.02, 1.0))
    finish(fig, [ax], "The bad rate on 36-month loans rose from 2013 to 2015",
           "Percent of loans charged off, by the year the loan was issued", "bad_rate_by_year.png")


def main():
    results = read_results()
    FIGURES.mkdir(parents=True, exist_ok=True)
    grouped_columns(results["1. Grade"], "grade", list("ABCDEFG"),
                    "The bad rate rises with every grade, from A to G",
                    "Percent of loans charged off, by Lending Club grade", "bad_rate_by_grade.png")
    income = results["3. Income"]
    grouped_columns(income, "income_band", sorted(income["income_band"].unique()),
                    "The higher the income, the lower the bad rate",
                    "Percent of loans charged off, by yearly income", "bad_rate_by_income.png")
    purpose_chart(results["2. Purpose"])
    year_chart(results["8a. Year"])
    print("Saved:", ", ".join(sorted(path.name for path in FIGURES.glob("*.png"))))


if __name__ == "__main__":
    main()
