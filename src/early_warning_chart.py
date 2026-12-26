"""Draw the early warning chart from the results of sql/08_early_warning.sql.

Run:  python src/early_warning_chart.py
"""
import duckdb

from load_data import DATA
from make_charts import FIGURES, GREY, GRID, INK, ROOT, finish, plt

LINES = {6: "#86b6ef", 9: "#257de0", 12: "#104281"}  # one blue, darker for older loans


def read_shares():
    """Run the SQL file, then read the table it built."""
    with duckdb.connect(str(DATA / "loans.duckdb"), read_only=True) as con:
        con.execute((ROOT / "sql" / "08_early_warning.sql").read_text())
        return con.execute("SELECT age, quarter, 100 * share AS pct FROM shares ORDER BY age, quarter").df()


def main():
    shares = read_shares()
    quarters = sorted(shares["quarter"].unique())
    fig, ax = plt.subplots(figsize=(9, 5.2))
    fig.subplots_adjust(left=0.07, right=0.85, top=0.80, bottom=0.12)
    first, last = quarters.index("2015 Q1"), quarters.index("2015 Q4")
    ax.axvspan(first - 0.5, last + 0.5, color="#f1f3f5", zorder=0)
    ax.text((first + last) / 2, 6.55, "2015 loans", ha="center", color=GREY, fontsize=10)
    for age, color in LINES.items():
        rows = shares[shares["age"] == age]
        places = [quarters.index(quarter) for quarter in rows["quarter"]]
        ax.plot(places, rows["pct"], color=color, linewidth=2, marker="o", markersize=5)
        ax.text(places[-1] + 0.35, rows["pct"].iloc[-1], f"{age} months: {rows['pct'].iloc[-1]:.1f}%",
                va="center", color=INK, fontsize=10)
    ax.set_xlim(-0.5, len(quarters) - 0.5)
    ax.set_ylim(0, 7)
    ax.yaxis.set_major_formatter("{x:.0f}%")
    ax.grid(axis="y", color=GRID)
    ax.set_xticks(range(len(quarters)), [q[5:] + ("\n" + q[:4] if q.endswith("Q1") else "") for q in quarters], fontsize=9)
    finish(fig, [ax], "The early signs rose slowly in 2015, then jumped in 2016",
           "Share of 36-month loans that stopped being paid within 6, 9 and 12 months, by the quarter they were issued",
           "early_warning.png")


if __name__ == "__main__":
    main()
